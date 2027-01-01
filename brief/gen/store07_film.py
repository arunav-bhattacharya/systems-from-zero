#!/usr/bin/env python3
"""The script of the film of store-07, "The index is there, and nobody uses it". Run: python3 brief/gen/store07_film.py
It writes videos/films/store-07/story.json and commands.txt. Each output that the film shows is in brief/runs/store-07: film.log (ten million payments in PostgreSQL 18) and price.log (new rows)."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
S = []
def step(title, picture, *lines, **k): S.append({"title": title, "picture": picture, **k, "lines": list(lines)})

step("The index is there, and nobody uses it",
     "Grace at her desk in the office, a laptop in front of her. The window of the laptop: the statement of December for shop 1000, and a wheel that turns for nearly three seconds. Then a line: the index, with the shop and the date in it. Behind the scene: a wall with many small doors in exact rows, and 12 red doors spread over the full wall. A person with a list walks from one to the next. Expected: “400 entries, one place”. Wrong: “All rows read”. At the title, the 12 doors stand side by side in one short green row.",
     "A shop asks for its December statement, a list of its payments. This takes nearly three seconds.",
     "Grace knows a cure: an index, a sorted list beside the table, with a quick way to each value.",
     "She looks, and an index is already there. The shop and the date are both in it.",
     "But each statement still takes nearly three seconds, and no error comes.",
     "In this index, the rows of one shop lie far apart. So the database reads the whole table.",
     "The topic is the plan of a query: the steps that the database takes to find your rows.",
     "In this video, you read such a plan, and you make an index that really helps.",
     open={"problem": "The statement of one shop takes nearly three seconds. The right index seems to be there, and no error comes.",
           "topic": "The plan of a query", "promise": "You read a plan from the bottom to the top, you put the columns of an index in the right order, and you name four reasons why an index is ignored."})
step("The table and its index",
     "Grace, a round portrait. Her terminal: \\d payments, and below it the two lines of the indexes: payments_pkey PRIMARY KEY (payment_no) and payments_customer_idx (customer_id, shop_id, paid_at). Beside it a card: 10,000,000 payments, 500,000 customers, 2,000 shops. Then the statement: shop 1000, December 2026, 400 rows, two columns: time and amount.",
     "Grace is a developer at Fernpay, the payment app. Its table has ten million payments of one year.",
     "They come from five hundred thousand customers, and they go to two thousand shops.",
     "The statement is for shop one thousand. In December, it has four hundred payments.",
     "For each one, the statement shows the time and the amount, and the newest one comes first.",
     "Grace asks the database which indexes the table has.",
     "One of them has three columns: the customer, the shop, and the time of the payment.",
     "Somebody made it for another list: all payments of one customer.",
     "Two of these columns are in the question of Grace too. So why does it not help?")
step("A telephone book",
     "An old thick telephone book on a small table, open. Two columns of names: “Miller, Adam”, “Miller, Anna”, “Miller, Ben” stand one below the other in green. A hand opens the book near the middle and goes to M.",
     "Think of an old telephone book. It is sorted by the last name, and then by the first name.",
     "You look for all people with the last name Miller. You open the book at the letter M.",
     "All the Millers stand one after the other, and soon you have them all.",
     "With the first name too, it is even quicker, because the Millers are sorted again inside.")
step("All people with the name Anna",
     "The same book. The question on a small paper: “all Annas”. One Anna lights up in red on each of many pages: “Adams, Anna”, “Baker, Anna”, “Miller, Anna”, “Young, Anna”. The hand turns page after page. At the edge of the picture a small second book: sorted by first name.",
     "Now you look for all people with the first name Anna. Where do you open the book?",
     "One Anna is with the letter A, the next one with B, and one with Y. They are everywhere.",
     "The first name is in the book. But the order begins with the last name.",
     "So the order does not help you, and you read the book from the start to the end.")
step("A second book",
     "The thick book and beside it a second one, with another colour: sorted by the first name. It is open at A: “Anna Adams”, “Anna Baker”, “Anna Young”, one below the other, in green. Then a new person comes with a paper, and a hand writes the name into the first book and into the second one.",
     "What helps? A second book with the same people, sorted by the first name.",
     "There, all the Annas stand one after the other, and you open only one place.",
     "But this book has a price. When a new person comes, you must write the name into both books.",
     "So you do not make a third book when nobody asks for it.")
step("The shop is in many places",
     "Six entries as a list with three columns: customer, shop, day. 1, 7, 10 December. 1, 1000, 12 December. 2, 30, 3 December. 2, 1000, 20 December. 3, 12, 15 December. 3, 1000, 5 December. First the group “customer 1” gets a green frame. Then the three lines with shop 1000 get red: lines 2, 4 and 6. Below: 400 payments of 400 customers: 400 places.",
     "An index with more than one column has the same kind of order. Here are six entries as an example.",
     "They are sorted by the customer first, then by the shop, and then by the day.",
     "All payments of customer one stand side by side. This is what the other list needs.",
     "But shop one thousand is in line two, in line four, and in line six.",
     "In the real table, the four hundred payments come from four hundred different customers.",
     "So they lie in four hundred places of the index.",
     "But the question names no customer, so the database does not know where to begin.",
     "This is only an idea. Now Grace wants a proof.")
step("Ask the database",
     "The terminal. Grace types EXPLAIN (ANALYZE, COSTS OFF) and the small query: SELECT paid_at, amount FROM payments WHERE customer_id = 4242 ORDER BY paid_at DESC. Two small cards come, each at its word: EXPLAIN: show the plan. ANALYZE: run it, and count. COSTS OFF stays small and grey in the command, and the voice does not explain it.",
     "The database can tell you what it does. You write the word EXPLAIN before your query.",
     "Then you do not get the rows. You get the plan, with one part for each step.",
     "The word ANALYZE means: really run the query, and count the work of each step.",
     "So be careful with a query that changes rows. With this word, it really changes them.",
     "Grace begins with a quick question: all payments of customer forty-two forty-two.")
step("Read it from the bottom",
     "The real plan, two steps, the other lines as “...”: Sort (rows=14.00), Sort Key: paid_at DESC, and below it, further to the right: Index Scan using payments_customer_idx (rows=14.00), Index Cond: (customer_id = 4242). First the lower step lights up. Then 14 small rows go up along an arrow into the Sort. Then the finished list leaves at the top.",
     "This plan has two steps. Which one runs first?",
     "Not the top one. Begin with the step furthest to the right. Here, it is the lowest one.",
     "It is called Index Scan. It goes down the index to customer forty-two forty-two.",
     "It finds fourteen payments, and it gives them to the step above.",
     "This step is the sort. It gets the fourteen rows, and it puts the newest one first.",
     "So you read a plan from the bottom to the top, because the rows go this way.")
step("Count the pages",
     "The line Buffers: shared hit=4 read=14 of the Index Scan, large. hit = already in the memory, read = from outside. An index as a small tree with four levels: 4 pages light up, one in each level. Then 14 pages of the table, one row in each. The sum: 4 + 14 = 18.",
     "One more line is important. It begins with the word Buffers.",
     "A table and an index are files of pages. A page is a block of eight kilobytes.",
     "Buffers counts how many pages this step used. Here, it is eighteen.",
     "Where do they come from? An index is a tree, and this one has four levels.",
     "So the way down takes four pages. There, it finds fourteen addresses: on which page each row lies.",
     "Here, each row lies on another page of the table. Four and fourteen is eighteen.",
     "Grace counts pages and not time, because the time changes from run to run.")
step("Now the slow question",
     "The terminal: the statement with EXPLAIN (ANALYZE, COSTS OFF). The real plan with its three steps, one indented below the other: Gather Merge, Sort, Parallel Seq Scan on payments. The lowest one gets red. The filter line stands there in short form with “...”. Beside it: the name payments_customer_idx, grey, with a cross: it is in no line.",
     "Now Grace asks for the plan of the statement: shop one thousand, in December.",
     "She begins at the bottom again. The lowest step is a Seq Scan. Seq is short for sequential.",
     "It means: read the table from the start to the end, and look at each row.",
     "The two steps above it sort the rows, and put them together.",
     "And the index? Its name is in no line of this plan.")
step("How many rows did it throw away?",
     "Three lines out of the plan: rows=133.33 loops=3, and Rows Removed by Filter: 3333200. Three workers with one third of the table each. Calculation, one line at a time: 133.33 x 3 = 400 rows that stay. 3,333,200 x 3 = 9,999,600 rows that go. Together 10,000,000.",
     "The plan says about one hundred thirty-three rows. But the statement has four hundred. Why?",
     "Look at the word loops. It says how many times this step ran. Here, it is three.",
     "Her database is PostgreSQL. For this table, it uses three processes, and each one reads a part.",
     "The number of rows is the average for one of them. So multiply it by three: four hundred.",
     "Rows Removed by Filter says how many rows a step read and threw away.",
     "Each process threw away more than three million. Together, it is nearly ten million.")
step("Four numbers for each step",
     "A table with four lines and two columns, customer 4242 and shop 1000: rows that stay (14, 400), loops (1, 3), rows removed (0, 9,999,600), pages (18, 222,272). The last two numbers of the right column are red.",
     "Look for four numbers in each step of a plan.",
     "Rows: how many come out? Loops: how many times did the step run?",
     "Removed: how many rows did it read for nothing? And Buffers: how many pages did it use?",
     "The question for one customer used eighteen pages, and it threw away no row.",
     "The statement used more than two hundred twenty-two thousand. This is the whole table.",
     "Many removed rows are the best hint. They say: here, a good index can help.")
step("Why the database says no",
     "Left: the index as one long row of pages, with 400 red points spread over it. Below: the database goes through all of it: 49,674 pages. A small calculation: 1 page in order = 1, 1 jump = 4, so the guess is 325,000 for the index and 296,000 for the table. Then the real times: 0.3 s and 2.6 s. Right: the test table with one customer: one short row, one green place. Between them the sentence: same question, same index.",
     "Why does the database not take the index that is there? In a copy, Grace forbids the Seq Scan.",
     "Now it uses the index, but it reads all of it, from the first page to the last one.",
     "These are about fifty thousand pages.",
     "Why not take this way? The database reads the table in order, but in the index it expects jumps.",
     "It counts a jump as four pages in order. So it guessed that the index is more work.",
     "In this test, the guess was wrong: the index was quicker. But fifty thousand pages are too many.",
     "Why did nobody see this before? The table for the tests has only one customer.",
     "There, the database goes to this customer, then to the shop, and it is quick.")
step("First try: the date in front",
     "The terminal: CREATE INDEX payments_day_shop ON payments (paid_at, shop_id); Then the plan: Index Scan Backward using payments_day_shop, Index Cond with both columns in short form, Buffers: shared hit=3652. The index as a long row with the days 1 to 31 December: one wide blue band, and in it 400 small green points.",
     "So Grace needs another index, without the customer. Two columns are left: the date and the shop.",
     "Which one comes first? First try: the date, because the statement is for one month.",
     "The plan looks good now. It says Index Scan, and it names both columns.",
     "But look at the pages. It still needs more than three thousand six hundred.",
     "All shops have payments in December. In this index, they are mixed.",
     "So the database goes through nearly eight hundred fifty thousand entries: all of December.",
     "The name Index Scan is not enough. Always look at the number of pages too.")
step("The shop in front",
     "The terminal: CREATE INDEX payments_shop_idx ON payments (shop_id, paid_at); The index as a long row with shops: 999, 1000, 1001. Shop 1000 is one short block, and inside it the months stand in order. December is the green end of the block. Count: 5 pages of the index, 395 pages of the table, together 400.",
     "Second try: Grace puts the shop first, and then the date.",
     "Now all payments of shop one thousand stand side by side, and inside, the dates are in order.",
     "So December is one place. The database goes down to it, and it reads four hundred entries.",
     "For this, it needs only five pages of the index.",
     "The rows themselves lie on three hundred ninety-five pages of the table.",
     "Together, these are four hundred pages.")
step("What is equal comes first",
     "The six entries again, two lists side by side. Left, sorted by day: 3, 5, 10, 12, 15, 20 December, shop 1000 is in lines 2, 4 and 6. Right, sorted by shop: 7, 12, 30, and then three times 1000 with 5, 12, 20 December: one green block. Below, the query in two parts: shop_id = 1000 (equal), paid_at from ... to ... (range).",
     "Why does this order work? Look at the six entries again, now without the customer.",
     "Sort them by the day. Then shop one thousand is in line two, four and six.",
     "Sort them by the shop. Now its three lines stand together, and their days are in order.",
     "The question has two parts. The shop is equal to one value.",
     "The date lies between two values: this is a range.",
     "One equal value gives one block. Inside this block, a range is one piece of it.",
     "But with the range in front, all shops of the month are mixed.",
     "So this is the rule: first the columns with one equal value, then the column with the range.")
step("Save the way to the table",
     "One entry of the index: shop 1000, 31 December 21:58, address of the row. An arrow goes to the table to get the amount: 9401. Four hundred such arrows. Then the terminal: CREATE INDEX ... (shop_id, paid_at) INCLUDE (amount); The entry gets one more field: 9401. The arrows go away. The plan: Index Only Scan, Heap Fetches: 0, 7 pages. A small line: “a row that just changed still needs a trip to the table”.",
     "Of these four hundred pages, nearly all are pages of the table. Why does the database go there?",
     "The statement shows the time and the amount. The time is in the index, but the amount is not.",
     "So it goes to the table for each payment, only to get the amount.",
     "Grace makes the index again, and she adds the amount with the word INCLUDE.",
     "The amount does not change the order. It only travels in each entry.",
     "Now the plan says Index Only Scan. All that the statement needs is in the index.",
     "It uses seven pages, and not four hundred.",
     "The price is room on the disk: the index gets more than one quarter larger.")
step("An index for some rows",
     "A long row of 100 payments: 99 grey “done”, one blue “open”. The terminal: CREATE INDEX payments_open_idx ON payments (paid_at) WHERE status = 'open'; Two bars on one scale: an index with all rows 301 MB, an index with the open ones 2 MB. Below both: the same search, 18 pages and 17 pages.",
     "Each morning, the support team looks at the open payments, the oldest ones first.",
     "Of one hundred payments, ninety-nine are done, and only one is open.",
     "An index with all ten million rows helps, but ninety-nine of one hundred entries are for nothing.",
     "So Grace writes a condition behind the index: only the rows that are open.",
     "This is called a partial index. It has one hundred thousand entries, and not ten million.",
     "It needs two megabytes, not three hundred. The search needs as few pages as with the large one.",
     "But it answers only questions that name the same condition.")
step("A function hides the column",
     "Left: the sorted index of emails, as they were typed: “Person4242@example.com”. The question: lower(email) = 'person4242@example.com'. A machine “lower” stands between the index and the question. The plan: Seq Scan on customers. Then the cure: a second list, sorted by lower(email), and the plan: Index Scan, 4 pages.",
     "You know one reason now why an index is ignored: the question does not name its first column.",
     "The second reason is a function. People type their emails with large and small letters.",
     "So the query changes each email to small letters, and then it compares.",
     "But the index is sorted by the email as it was typed. It does not know the changed value.",
     "So the database reads the whole table, and it changes each email.",
     "The cure: make an index on the result of the function. Then four pages are enough.")
step("The order starts at the front",
     "The sorted list of phone numbers: +1555000..., +1555001..., and the last four digits 4242 marked in red in many places. The question: “ends with 4242”. The plan: Seq Scan. Then the same numbers turned around: 2424..., side by side, green.",
     "The third reason: you know only the end of a value.",
     "A customer calls, and tells only the last four digits of the phone number.",
     "The index on the phone number is sorted from the first digit on, like the names in the book.",
     "So the numbers with this end are in many places, and the database reads the whole table.",
     "If you often ask this, make an index on the number, written from the end to the front.",
     "Turn the digits of the question too. Forty-two forty-two becomes twenty-four twenty-four.")
step("Sometimes the database is right",
     "The question: all payments of 50 euros or more: 5,052,316 rows, half of the table. Two ways on one scale: the scan: 222,272 pages, 2.5 s. The index, with the scan switched off in the copy: 5,045,509 looks at pages, 74 s. The scan gets the green tick.",
     "The fourth reason is a good one. Grace wants a list of all payments of fifty euros or more.",
     "Grace makes an index on the amount. But the plan still says Seq Scan. Is the database wrong?",
     "Half of all payments are that large. So each page of the table has many of them.",
     "The scan reads each page one time. It needs less than three seconds.",
     "In the copy, Grace forces the index. It goes to the table five million times, for over one minute.",
     "An index is for a few rows out of many. So the database was right.")
step("An index for each question?",
     "One new payment and eleven arrows: into the table, and into ten trees. Two bars on one scale for one million new payments: one index 0.9 s, ten indexes 19 s (the middle one of five runs). Below, small: the written log 262 MB and 1,227 MB.",
     "So why does Grace not make ten indexes, one for each question?",
     "A new payment goes into the table. Then it goes into each index, at the right place.",
     "With ten indexes, this is one row and ten entries: eleven places to write.",
     "Grace puts one million payments into an empty table with one index. It takes about one second.",
     "With ten indexes, it takes about nineteen seconds.",
     "Each index makes some questions quick, and each new row slower.")
step("The index that nobody asks",
     "The terminal: SELECT indexrelname, idx_scan FROM pg_stat_user_indexes ... The result as a table with the name and the number of uses. The line payments_amount_idx has 0 and gets red; the others have 5, 50, 100 and 120. A small line: “example: 278 questions from a test”. A calendar: wait some weeks. A paper with three small marks: primary key, unique, other servers.",
     "Some indexes are there for years, and no question uses them. But each new row pays for them.",
     "How do you find them? The database counts how many times it uses each index.",
     "In the real database, she looks after some weeks. The index on the amount has the number zero.",
     "The list of large payments always reads the whole table, and no other question needs it.",
     "Before you remove one, wait for the end of a month, because some reports run only then.",
     "And keep each index that guards a rule, such as: no number comes two times.")
step("From the question to the rows",
     "One picture with four stations from the left to the right: the question (shop 1000, December), the plan (three lines, read from the bottom), the index (shop, date, amount), the entries (400, one green block). A small loop goes back from the plan to the index: change, and read again.",
     "You ask for the plan of a slow question, and you read it from the bottom.",
     "You look for many removed rows, and for many pages.",
     "Then you choose the columns: first the equal one, and then the range.",
     "You make the index, and you read the plan again. Now the entries of your rows stand side by side.")
step("When you need no index",
     "Three cards. A table with 1,000 rows, 23 pages, a scan of 0.1 ms: nobody sees a difference. The value “done”: 99 of 100 rows. A table that is written all day and nearly never read: each index only costs time.",
     "Sometimes the right answer is: no index.",
     "With one thousand rows, a scan takes less than one millisecond. Nobody sees a difference.",
     "For a list of all done payments, an index does not help, because nearly all rows are done.",
     "And when nobody searches in a table, such as a log, each index only costs time.",
     "So begin with few indexes. Add one when a plan shows you why.")
step("Dos and don’ts",
     "Two cards: Do and Do not, with three rows each.",
     "Do read the plan before you make an index, because the cause is often not what you think.",
     "Do put the equal column first, because then its rows stand side by side.",
     "Do test with many customers, because with one customer, each order looks quick.",
     "Do not trust the words Index Scan alone, because it can still read thousands of pages.",
     "Do not put a function around a column, because its index does not know the result.",
     "Do not keep an index that nobody uses, because each new row pays for it.")
step("The statement is there, and your turn",
     "First one line of the terminal: CREATE INDEX CONCURRENTLY payments_shop_idx ON payments (shop_id, paid_at) INCLUDE (amount); Then the statement of December: 400 rows, the newest one on top: 31 December, 21:58, 94.01 euros. The wall of step 1: the 12 doors stand side by side in green. The plan: Index Only Scan, 7 pages, less than 1 ms. Your turn: EXPLAIN ANALYZE, and the line “Rows Removed by Filter”.",
     "Grace makes the index in the real database, with the word CONCURRENTLY, so payments need not wait.",
     "She opens the December statement, and it is there at once.",
     "The plan says seven pages, and less than one millisecond. Before, it was the whole table.",
     "Now it is your turn. Take the slowest query of your app.",
     "Ask for its plan with EXPLAIN ANALYZE, if the query only reads.",
     "Begin at the bottom, and look for the words Rows Removed by Filter.",
     "If this number is large, you know where to look first.")

story = {
 "slug": "store-07", "lesson": "store-07", "title": "The plan of a query", "style": 2,
 "claim": "An index helps when the question names its first column, and the pages in the plan tell you if it did.",
 "idea": "Grace has an index with the shop and the date in it, and the statement of one shop still reads the whole table. A telephone book shows one time, in steps 3 to 5, why: it begins with the last name, and the question has only the first name. Then she asks the database. She reads a small plan from the bottom, learns four numbers, and finds the fault in the slow plan. She tries two orders of the columns, adds the amount to the index, and makes a small index for the open payments. At the end come three more reasons why an index is ignored, and the price of ten indexes.",
 "map": [["The index", "The telephone book"], ["The first column, the customer", "The last name"], ["The second column, the shop", "The first name"], ["The question with only the shop", "All people with the name Anna"], ["A new index that begins with the shop", "A second book, sorted by the first name"]],
 "limits": [
  "A telephone book is printed one time. An index gets each new row, so a second index costs time all day.",
  "The tables are made for this lesson: 10,000,000 payments of one year, 500,000 customers, 2,000 shops. All outputs are real runs in PostgreSQL 18 in Docker on a Mac, with its normal settings.",
  "The disk of the test is held at 500 MB in a second. Many disks in a cloud are slower, and the disk of a new computer is quicker. The times change from run to run.",
  "PostgreSQL 18 can also use an index without its first column. It jumps from value to value, and this helps when there are few values. With 500,000 customers, it reads the whole index.",
  "With narrow indexes, wide rows or other settings, PostgreSQL can choose to read the whole index and not the table. On this computer, this was quicker than the scan, but it was still about 50,000 pages.",
  "In steps 13 and 21, Grace works in a copy of the database, and she switches off a kind of scan for one test. Do not do this in a service.",
  "An Index Only Scan still goes to the table for a row that changed a short time ago, until the database cleans up (VACUUM).",
  "One million new rows in step 22 go into an empty table with no limit for the disk.",
  "With CONCURRENTLY, the index itself takes longer to make: about 7 seconds and not 5 in the test.",
  "The uses in step 23 come from a test with 278 questions.",
  "The six entries in steps 6 and 16 are an example. The names, the shops and the numbers are invented."],
 "poster": "1.9", "say": {"EXPLAIN": "explain", "ANALYZE": "analyze", "INCLUDE": "include", "CONCURRENTLY": "concurrently", "Seq Scan": "seek scan", "Seq": "seek"}, "fine": [],
 "view": {"open": [1], "analogy": [3, 5], "back": [6, 20], "job": [10, 14, 15, 17], "where": [2, 23], "when": [25], "dos": [26],
  "hard": {"the order of the index": [6, 13, 16], "a plan from the bottom": [7, 8, 9], "four numbers": [10, 11, 12], "which column first": [14, 15, 16], "richer and smaller": [17, 18], "why an index is ignored": [19, 20, 21], "the price": [22, 23]}},
 "steps": S}
F = ROOT / "videos/films/store-07"
F.mkdir(parents=True, exist_ok=True)
(F / "story.json").write_text(json.dumps(story, ensure_ascii=False, indent=1) + "\n")
(F / "commands.txt").write_text("""\\d payments

EXPLAIN (ANALYZE, COSTS OFF) SELECT paid_at, amount FROM payments WHERE customer_id = 4242 ORDER BY paid_at DESC;

EXPLAIN (ANALYZE, COSTS OFF) SELECT paid_at, amount FROM payments WHERE shop_id = 1000 AND paid_at >= '2026-12-01' AND paid_at < '2027-01-01' ORDER BY paid_at DESC;

CREATE INDEX payments_day_shop ON payments (paid_at, shop_id);

CREATE INDEX payments_shop_idx ON payments (shop_id, paid_at);

DROP INDEX payments_shop_idx;

CREATE INDEX payments_shop_idx ON payments (shop_id, paid_at) INCLUDE (amount);

CREATE INDEX payments_open_idx ON payments (paid_at) WHERE status = 'open';

CREATE INDEX customers_phone_end ON customers (reverse(phone) text_pattern_ops);

SELECT indexrelname, idx_scan FROM pg_stat_user_indexes WHERE relname = 'payments' ORDER BY idx_scan;

CREATE INDEX CONCURRENTLY payments_shop_idx ON payments (shop_id, paid_at) INCLUDE (amount);
""")
