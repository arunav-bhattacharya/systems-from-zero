# The tree inside an index: storyboard

**Claim:** A tree of sorted pages leads to one row in three or four looks, because each look at a page of signs throws away nearly all other pages.

**The idea:** Henry needs one old payment, and each search reads ten million rows. A hotel with signs shows one time, in steps 4 and 5, how three looks lead to one door. Then the film builds the tree from the ground: a sorted list, the search by halves, a page full of signs, signs for the signs. Emma makes the index, follows the real way of the number over four pages, and walks along the leaves for a range. A full page splits, and the tree grows at the top. At the end come the order of two columns, the price of an index, and the cases where a scan is right.

| Real thing | In the story |
|---|---|
| The root, a page of signs | The sign in the entrance hall |
| A page of signs below it | The sign on the floor |
| A leaf with its numbers in order | The corridor with its doors |
| A scan | To walk past each door |

## Where the comparison stops

1. A hotel never gets a new room between 4242 and 4243. A tree gets new numbers all day, and it must split its pages.
2. The table has 10,000,000 payments that are made for this lesson. All outputs are real runs in PostgreSQL 18 in Docker on a Mac. Each query runs in one process.
3. The disk of the test is held at 500 MB in a second. Many disks in a cloud are slower, and the disk of a new computer is quicker.
4. After the restart, the memory of the database is empty. The operating system can still have pages in its own memory.
5. The 5 pages for 100 million rows are calculated, and not measured.
6. The pages with 100 signs and the pages with 4 places are examples for the head. A real leaf of this index has 366 numbers.
7. In steps 20 and 21, some looks go to a small list beside the table, the visibility map. It says which rows the database need not check.
8. The names, the shop and the hotel are invented.

## Steps

| Step | Title | View | About |
|---|---|---|---|
| 1 | One payment in ten million rows |  | 48 s |
| 2 | The plan says: read everything |  | 32 s |
| 3 | The rows lie as they came |  | 47 s |
| 4 | A hotel with no signs |  | 23 s |
| 5 | Three looks to the door |  | 31 s |
| 6 | Cut it in half |  | 36 s |
| 7 | How many looks for ten million? |  | 33 s |
| 8 | Nearly each look is a trip to the disk |  | 40 s |
| 9 | A page full of signs |  | 36 s |
| 10 | Signs for the signs |  | 34 s |
| 11 | This is a B+tree |  | 35 s |
| 12 | Emma makes the index |  | 35 s |
| 13 | The way of our number |  | 35 s |
| 14 | From three seconds to nearly nothing |  | 32 s |
| 15 | Walk along the bottom |  | 31 s |
| 16 | A new number, and there is room |  | 27 s |
| 17 | The page is full |  | 33 s |
| 18 | The tree grows at the top |  | 43 s |
| 19 | Two columns, one order |  | 29 s |
| 20 | Three questions for one index |  | 41 s |
| 21 | Turn the order around |  | 33 s |
| 22 | The price of an index |  | 34 s |
| 23 | When a scan is good enough, or better |  | 41 s |
| 24 | The whole tree in one picture |  | 28 s |
| 25 | Dos and don’ts |  | 36 s |
| 26 | The payment is there, and your turn |  | 27 s |

Total: about 14:58.

### 1. One payment in ten million rows

**Picture:** Henry in his old bookshop, full shelves behind him, a customer with a book and a receipt. The app: payment number 4242424, and a wheel that turns for three seconds. Behind the scene: one very long, straight shelf with thousands of thin books. At the left end stands a small person with a lamp. Far at the right, one book is red. At the title, three signs stand one behind the other, and a short green line goes over them to the book.

1. Henry owns a bookshop. A customer brings a book back, and Henry needs the old payment.
2. He types the number from the receipt into the app. The answer needs three seconds.
3. He types the next number, and it needs three seconds again.
4. But the answer is right, and no error comes. In the first days of the app, it was quick.
5. The rows lie in no useful order. So the database reads all ten million, for each search.
6. The topic is the index: a sorted list beside the table, with a quick way to each row.
7. Inside it is a tree of pages. Some pages hold only signs, and they lead to the row.
8. In this video, you build such a tree on paper, and you count how many looks it needs.

### 2. The plan says: read everything

**Picture:** Emma, a round portrait. Her terminal with the plan: Seq Scan on payments, Rows Removed by Filter: 9999999, Execution Time: 3291.361 ms. Beside it: 1.4 GB, divided by 0.5 GB in a second, is about 3 seconds.

1. Emma builds Fernpay, the payment app. She asks the database for the plan of this search.
2. A plan shows how the database finds the rows. This one is a scan.
3. A scan reads the table from the start to the end, and it compares each number.
4. It found one row, and it threw away all the others: nearly ten million.
5. The table has one point four gigabytes. The disk reads half a gigabyte each second.
6. So the disk alone needs about three seconds, for each search.

### 3. The rows lie as they came

**Picture:** The table as a file of pages. One page is open: 55 rows. The first three numbers: 6180340, 2360679, 8541018. A question mark over 4242424: on which of the 181,824 pages? Small, beside it: the test table with 1,000 rows, 0.2 ms.

1. Why does the database not know where the row is?
2. Nobody made an index on the payment number. So the database has only the table.
3. A table is a file of pages. A page is a block of eight kilobytes, here with fifty-five rows.
4. A new row goes into a page with room. So the rows lie in the order in which they came.
5. Each shop gets its payment numbers in advance, in blocks of one hundred. So they come mixed.
6. The first three numbers are about six million, two million, and eight and a half million.
7. So nothing says on which page our row is. It can be any page.
8. The test table of Emma has only one thousand rows. There, a scan is so quick that nobody sees it.

### 4. A hotel with no signs

**Picture:** A very large hotel, a long corridor with doors. A guest with a suitcase and a key: 4242. No sign anywhere. The guest walks past the doors and reads each number.

1. Think of a very large hotel with six thousand rooms. You look for room forty-two forty-two.
2. You see no signs. So you walk past the doors, and you read the number on each one.
3. With ten rooms, this is fine. With six thousand, you walk the whole evening.
4. This is what a scan does with the rows of a table.

### 5. Three looks to the door

**Picture:** The same hotel with signs. In the entrance hall: “4000 to 4999: floor 4”. On floor 4: “4200 to 4299: to the left”. The corridor: doors in order, 4240, 4241, 4242. Three green ticks, and the other floors stay grey.

1. Now the hotel has signs. In the entrance hall, a sign says: four thousand and up, floor four.
2. On floor four, the next sign says: forty-two hundred to forty-two ninety-nine, to the left.
3. In this corridor, the doors stand in order, and soon you stand before your room.
4. These are three looks: two signs and one corridor.
5. And one look at the first sign was enough to leave out all other floors.
6. Can a table with ten million rows have such signs?

### 6. Cut it in half

**Picture:** A sorted list from 1 to 100. The looks one after the other: 50 too high, 25 too low, 37 too low, 43 too high, 40 too low, 41 too low, 42 found. The part that is out gets grey each time.

1. Signs need an order. So Emma first thinks of a list with all numbers, from small to large.
2. How do you search in it? Take a small list, from one to one hundred, and look for forty-two.
3. Look in the middle first, at fifty. This is too high, so the upper half is out.
4. The middle of the rest is twenty-five. This is too low. So now the lower part is out.
5. Then come thirty-seven, forty-three, forty and forty-one. With the seventh look, you have it.
6. This is a search by halves: each look throws away half of the rest.

### 7. How many looks for ten million?

**Picture:** A small table that grows line by line: 100 numbers: 7 looks. 200: 8. 1,000: 10. 1,000,000: 20. 10,000,000: 24.

1. Now make the list twice as long: two hundred numbers. How many looks do you need?
2. After the first look, one hundred numbers are left. So it is only one look more: eight.
3. Each time the list gets twice as long, you need one more look.
4. One thousand numbers need ten looks. For one thousand times more, double the list ten times.
5. So one million numbers need twenty looks at most, and ten million need twenty-four.
6. Twenty-four is much better than ten million. But is it good enough?

### 8. Nearly each look is a trip to the disk

**Picture:** The sorted list as a row of pages on a disk. An arm jumps: page in the middle, page at a quarter, and so on, about 15 jumps. The last looks stay inside one page. One page is open: 366 numbers, and only the one in the middle is blue. The answer: “higher”.

1. The list must still be there after a restart. So it lies on the disk, in pages, like the table.
2. The first looks are far away from each other. So each one needs another page from the disk.
3. The last looks stay inside one page. So twenty-four looks are about fifteen pages.
4. Each page is a trip to the disk, and the search waits.
5. Now look at one of these pages. It holds more than three hundred numbers, but we used only one.
6. One number gives one answer: higher, or lower. So we read a full page, and only one half is out.
7. How can one page throw away more?

### 9. A page full of signs

**Picture:** 100 pages with 100 numbers each: page 1 begins with 1, page 2 with 101, page 43 with 4,201, page 44 with 4,301. Above them one page with 100 signs: “from 4,201: page 43”. The number 4,242. One sign lights up, 99 pages get grey.

1. Take ten thousand numbers in order. Put one hundred into each page. So you have one hundred pages.
2. Now write one more page. It has one hundred signs, and each sign has a first number and a page.
3. You look for forty-two forty-two. One sign says: from forty-two hundred one, page forty-three.
4. The next sign says: from forty-three hundred one. This is too high, so page forty-three is right.
5. To compare one hundred signs is quick, because the page is in memory now.
6. So you read one page of signs, and ninety-nine of the one hundred pages are out.

### 10. Signs for the signs

**Picture:** A calculation, one line at a time: 1 page: 100 numbers. 1 level of signs: 100 x 100 = 10,000. 2 levels: 100 x 10,000 = 1,000,000. 3 levels: 100 x 1,000,000 = 100,000,000. Beside each line: the number of looks, 1, 2, 3, 4.

1. With more than ten thousand numbers, one page of signs is not enough. You need many of them.
2. Then which page of signs is the right one? Do the same again: one page with signs for the signs.
3. Now calculate. One page holds one hundred numbers.
4. With one level of signs above, it is one hundred times one hundred: ten thousand.
5. Two levels give one hundred times more: one million. Three levels give one hundred million.
6. So each level costs one more look, and it gives you one hundred times as many numbers.

### 11. This is a B+tree

**Picture:** The tree with three levels. At the top: the root, a page of signs. In the middle: more pages of signs. At the bottom: the leaves, with all numbers in order, and beside each number an address (page, slot). Below, apart: the table.

1. Draw it. At the top is one page with signs. Below it are more pages with signs.
2. At the bottom are all the numbers, in order.
3. Beside each number is the address of its row: the page, and the slot, its place in this page.
4. This is called a B plus tree. The top page is the root, like the sign in the entrance hall.
5. The pages at the bottom are the leaves, like the corridors with the doors.
6. A normal index in PostgreSQL is such a tree. The rows themselves stay in the table.

### 12. Emma makes the index

**Picture:** The terminal: CREATE INDEX payments_no_idx ON payments (payment_no); Then the real tree with its counts: 1 root with 97 signs, 97 pages of signs, 27,323 leaves. Then the product: 27,323 x 366 = about 10,000,000. 214 MB.

1. Emma types one line: make an index on the payment number.
2. The database reads all rows, sorts the numbers, and writes the pages. This takes twelve seconds.
3. A real page has room for about four hundred entries. So how many levels does this tree have?
4. The root is not full. It needs only ninety-seven signs, for ninety-seven more pages of signs.
5. Each of them leads to about two hundred eighty leaves. Together, these are twenty-seven thousand.
6. And each leaf holds three hundred sixty-six numbers. Together, these are ten million.
7. So three levels are enough.

### 13. The way of our number

**Picture:** The real way, page by page. Root: “from 4157761: page 11405”. Page 11405: “from 4242307: page 11634”. Leaf 11634: 4242424, address (178599, 12). Then page 178599 of the table, slot 12: shop 7, 24 November 2026, 53.24 euros.

1. Now follow the number from the receipt. The database begins at the root.
2. It takes the last sign that is not higher than our number. This sign leads to the next page.
3. There it does the same again, and the sign leads to a leaf.
4. In the leaf is our number, and beside it the address of the row.
5. The address says: this page of the table, this slot. The database reads the page, and has the row.
6. Count them: three pages of the tree, and one page of the table. These are four pages.

### 14. From three seconds to nearly nothing

**Picture:** The terminal: EXPLAIN of the same query. Index Scan using payments_no_idx, Buffers: shared read=4, Execution Time: 0.270 ms. Two bars: 181,824 pages and 4 pages. A small line: 100,000,000 rows: 4 levels, 5 pages.

1. Emma starts the database again, so that its own memory is empty. Then she runs the same search.
2. The line with the word buffers counts the looks at pages. It says four.
3. Before, it was nearly one hundred eighty-two thousand pages.
4. Here, the time is zero point three milliseconds, in place of three seconds.
5. And with one hundred million rows? The root has no room for ten times more signs.
6. So the tree gets one more level. We calculate five pages for each search.

### 15. Walk along the bottom

**Picture:** Three leaves side by side: 11633, 11634, 11635, each with a link to the next one. One line goes down from the root to 4242000, and then it walks to the right, up to 4242999. Count: 2 pages of signs + 3 leaves = 5.

1. The support team asks for one thousand payments with numbers in a row.
2. Does the database go down the tree one thousand times? No. It goes down once, to the first number.
3. Each leaf has a link to the next leaf. So the database walks along the bottom.
4. It stops when a number is too high. These are two pages of signs and three leaves: five pages.
5. The numbers came mixed. So the rows lie on one thousand pages, and it must read them too.

### 16. A new number, and there is room

**Picture:** A small leaf with four places: 10, 20, 40, and one free place. 30 comes, 40 moves one place, 30 goes in. Below, grey: one long list with no free place, and a new number in the middle pushes all later numbers.

1. New payments come all day. How does the tree stay sorted?
2. Take a small tree, where a page has only four places. It is only one leaf: ten, twenty, forty.
3. Now thirty comes. The database searches for its place in the leaf: after twenty, before forty.
4. It has one free place. Forty moves over, and thirty goes in.
5. In one long list, all later numbers must move. Here, only one page changes.

### 17. The page is full

**Picture:** The leaf: 10, 20, 30, 40, full. 25 comes. A second page appears: 10, 20 stay, and 25, 30, 40 go to the new page. A link goes from the first to the second. Above them a new page with one sign: “from 25: the new page”.

1. The next number is twenty-five. The page is full, and a page cannot grow.
2. So the database takes a new page, and it cuts the old one in two.
3. Ten and twenty stay. Twenty-five, thirty and forty go to the new page. Both have room again.
4. But how does a search find the new page? It needs a sign. So a page above must get one.
5. Here, no page is above yet. So the database makes one, with the sign: from twenty-five, new page.
6. This is called a page split.

### 18. The tree grows at the top

**Picture:** The small tree after more numbers: signs 25, 40, 60, 80 (full), five leaves. 120 comes: its leaf splits, and the sign 100 has no room. The page of signs splits: 25, 40 and 80, 100. 60 goes up into a new root. All leaves stay on one line.

1. More numbers come, and more leaves split. Now the page of signs has four signs, so it is full too.
2. One hundred twenty comes. Its leaf splits, and a fifth sign must go in.
3. Now the signs are twenty-five, forty, sixty, eighty and one hundred. A page has four places.
4. So do the same again: cut the page of signs in two. The sign in the middle, sixty, goes up.
5. It goes into a new page at the top. This is the new root.
6. New leaves make the tree wider. But it gets a new level only at the top.
7. So all leaves are equally far from the root, and each search needs the same number of looks.

### 19. Two columns, one order

**Picture:** Four rows in the order shop, day: 1 Monday, 1 Tuesday, 2 Monday, 2 Tuesday. “Shop 1”: one block, green. “Monday”: two places apart, clay.

1. Henry has another question: how many payments did my shop have on the twenty-fourth of November?
2. An index can have two columns, the shop and the day. But which one comes first?
3. Take two shops and two days. Sort by the shop, and inside each shop, by the day.
4. Shop one Monday, shop one Tuesday. Then shop two Monday, and shop two Tuesday.
5. All rows of shop one stand side by side. But the two Mondays stand apart.

### 20. Three questions for one index

**Picture:** The index (shop, day). Three questions with their looks at pages. First question, shop 7 and 24 November: 4, drawn as 3 pages of the index and 1 look at the visibility map, and the table stays grey. Shop 7: 13. 24 November: 7,537. For the third one: a comb of many short ways down, one for each shop, Index Searches: 2501.

1. Emma makes this index, with the shop first. Then she asks three questions and counts the looks.
2. To count, the database needs only the entries in the index. It does not read the rows.
3. How many had Henry's shop on one day? Four looks at pages. And in the whole year? Thirteen looks.
4. And how many had all shops on one day? More than seven thousand five hundred looks.
5. PostgreSQL goes down the tree for each shop: two thousand five hundred times three looks.
6. This way is new in version eighteen, and it is better than a scan of the whole table.
7. But the day lies in two thousand five hundred places.

### 21. Turn the order around

**Picture:** The same three questions side by side for (shop, day) and (day, shop): 4 and 4, 13 and 1,113, 7,537 and 35. The largest number in each column is clay, the smallest one is green.

1. Now Emma turns the order around: first the day, then the shop.
2. One day for all shops needs thirty-five looks now. This is much better.
3. But all payments of one shop need more than one thousand one hundred looks, and not thirteen.
4. So no order is right for all questions. When a question names both columns, both orders are quick.
5. When it names only one column, this column must come first.
6. In the app, each shop looks at its own payments all day. So Emma takes the shop first.

### 22. The price of an index

**Picture:** One new row and three arrows: into the table, into the tree of the numbers, into the tree of shop and day. Three bars on one scale, one million new rows: no index 1.0 s, one index 4.9 s, two indexes 8.2 s (the middle one of five runs).

1. If an index helps so much, why does Emma not make one for each column?
2. A new row goes into the table. And it must also go into each tree, at the right place.
3. Emma copies one million payments into an empty table. With no index, this takes about one second.
4. With one index, it takes about five seconds, and with two, between six and ten.
5. And the tree needs room on the disk: two hundred fourteen megabytes for this one.
6. So an index is right only when somebody asks its question.

### 23. When a scan is good enough, or better

**Picture:** Two cards. Left: the test table, 1,000 rows, 0.2 ms with a scan, and 0.05 ms with an index: nobody sees the difference. Right: the sum of all payments above number 4,000,000, 6,000,000 rows. The plan: Seq Scan, and the index lies beside it, grey.

1. Sometimes a scan is good enough, or even better than an index.
2. A small table is one case. With one thousand rows, a scan takes zero point two milliseconds.
3. An index makes this quicker, but nobody sees the difference. So you do not need it.
4. The other case is a question for most of the rows, such as the sum of six million payments.
5. The index is there, but these rows lie on nearly all pages. So it does not save a page.
6. To read all pages in order is the least work. So the database does not use the index here.
7. An index is for a few rows out of many.

### 24. The whole tree in one picture

**Picture:** The full map with all its words: root, pages of signs, leaves, links between leaves, address, table. A blue line for one search, a second line along the bottom for a range, and a split at the right edge.

1. Look at the whole tree one more time. A search begins at the root.
2. Each page of signs leads to one page below, and all the others are out.
3. The leaf has the number and the address. The address leads to one page of the table.
4. For many numbers in a row, the links of the leaves show the way.
5. And when a page is full, it splits, and the page above gets one more sign.

### 25. Dos and don’ts

**Picture:** Two cards: Do and Do not, with three rows each.

1. Do index a column that you search for a few rows, because then a few pages are enough.
2. Do put the column first that your questions name, because then its rows stand side by side.
3. Do count the pages in the plan, because the time changes from run to run.
4. Do not test only with a small table, because there a scan is quick too.
5. Do not make an index on each column, because each new row pays for all of them.
6. Do not add one on the shop alone, because the index with shop and day answers this already.

### 26. The payment is there, and your turn

**Picture:** Henry types 4242424, and the payment is there: 24 November 2026, 53.24 euros. The customer gets the money back. Your turn: a slow search by one column, EXPLAIN, Seq Scan?

1. The index is live. Henry types the number, and the payment is there at once.
2. It is from the twenty-fourth of November. The customer gets the money back.
3. Now it is your turn. Take your slowest search by one column, and ask the database for its plan.
4. Do you see a scan of a large table, and only a few rows come out?
5. Then look if this column has an index.
