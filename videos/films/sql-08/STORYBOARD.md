# Pages of a long list: storyboard

**Claim:** Do not count the rows that you skip, because the list moves. Remember the last row, and go on after it.

**The idea:** A payment is in the table, and on no page of the app. The line at a bakery shows one time, in steps 3 and 4, how counting fails when one person goes home, and how a green hat helps. Then the film shows LIMIT and OFFSET, a row that leaves and a row that comes, the cursor with time and number, and the cost to skip: 100,000 rows read to show 20. At the end, the same idea gives the three largest payments of each shop, with LATERAL and the right index.

| Real thing | In the story |
|---|---|
| The list of payments | The line of people |
| OFFSET 20 | Count twenty heads from the front |
| The cursor | The person with the green hat |
| A row that leaves | A person who goes home |

## Where the comparison stops

1. In a line, the person who was forgotten can call out. A row that is on no page says nothing.
2. The list of Miriam has 60 payments, and the list of the support team has 1,000,000. Both are made for this lesson, and all outputs are real runs in PostgreSQL 18 on Linux.
3. The times are from a computer with all data in memory. With data on a disk, a high page is much slower.
4. The 70 seconds of step 18 are calculated: 2,500 times 28 milliseconds, measured with 20 shops.
5. A cursor does not show a row that gets a new time and moves behind the reader. It also keeps its place when the remembered row is deleted.
6. The names, the hotel and the bakery are invented.

## Steps

| Step | Title | View | About |
|---|---|---|---|
| 1 | The payment that is on no page |  | 42 s |
| 2 | It is in the table |  | 22 s |
| 3 | A line at the bakery |  | 22 s |
| 4 | One person goes home |  | 23 s |
| 5 | How an app cuts a list |  | 29 s |
| 6 | One row leaves the list |  | 29 s |
| 7 | One row comes two times |  | 23 s |
| 8 | Remember the row |  | 28 s |
| 9 | The question in SQL |  | 28 s |
| 10 | Why the time is not enough |  | 27 s |
| 11 | What does it cost to skip? |  | 22 s |
| 12 | Emma measures it |  | 23 s |
| 13 | All pages together |  | 24 s |
| 14 | An index knows the order |  | 27 s |
| 15 | Page five thousand in no time |  | 22 s |
| 16 | The price |  | 22 s |
| 17 | Three rows for each shop |  | 29 s |
| 18 | It needs the right index |  | 21 s |
| 19 | Count, or remember |  | 22 s |
| 20 | When is counting fine? |  | 20 s |
| 21 | Dos and don’ts |  | 35 s |
| 22 | The proof, and your turn |  | 22 s |

Total: about 9:22.

### 1. The payment that is on no page

**Picture:** Miriam in the waiting room of a doctor, with a phone. On the phone: the payments, page 1, page 2, page 3, and no payment to the doctor. Behind the scene: an escalator from the side, with numbered steps. A person counts 20 steps. A step at the top disappears, all numbers move, and one step slips past in red. At the title, a hand holds one step with a name, and the next steps follow in green.

1. Miriam is at the doctor. She paid already, and the reception asks for the proof.
2. She opens her payments in the app, page by page, up to the end. This payment is on no page.
3. But each page looks complete. No page has a gap, and no error comes.
4. The app counts the rows to find the next page.
5. While she reads, one row leaves the list, and all numbers move. So the app jumps over one payment.
6. The topic is pages of a long list: how to cut them, and how to lose no row.
7. In this video, you remember a row, and not a number, and you see why a high page is slow.

### 2. It is in the table

**Picture:** Emma, a round portrait. The table: id 40, Doctor, 40 euros, 13 March. Three pages on the phone: 20 rows, 20 rows, 19 rows. The doctor is on none of them. On the list now: row 20.

1. Emma is a developer at Fernpay, the payment app. She looks into the table of the payments.
2. The payment is there: number forty, to the doctor, for forty euros.
3. She opens the same list now. The doctor is there, as the last row of page one.
4. So the fault is there only sometimes. What was different for Miriam?

### 3. A line at the bakery

**Picture:** A line of people at a bakery. A helper asks the first 20 for their order, and goes to the kitchen. The helper comes back, counts 20 heads from the front, and starts at number 21.

1. Think of a long line at a bakery. A helper asks the first twenty people what they want.
2. The helper brings this to the kitchen, and comes back for the next twenty.
3. To find the place, the helper counts twenty heads from the front, and asks number twenty-one.
4. This works as long as the line stands still.

### 4. One person goes home

**Picture:** The same line. Number 5 goes home. All others move up by one. The old number 21 is number 20 now. The helper counts 20 heads, and jumps over this person. Then the cure: the helper remembers the last person, a woman with a green hat, and asks the next one.

1. But while the helper is in the kitchen, number five goes home, and all others move up.
2. The old number twenty-one is number twenty now.
3. The helper counts twenty heads, and starts after this person. So nobody asks this person at all.
4. A better way is simple: remember the last person, the one with the green hat. Then ask the next one.

### 5. How an app cuts a list

**Picture:** A list of 60 rows, sorted by time, the newest first. ORDER BY. LIMIT 20: a frame around rows 1 to 20. OFFSET 20: the frame is at 21 to 40. Page 3: OFFSET 40.

1. Back to the app. Miriam has sixty payments, and the newest one is at the top.
2. A phone shows twenty at a time. In SQL, the word LIMIT says how many rows you want.
3. The word OFFSET says how many rows the database skips first.
4. Page one skips nothing. Page two skips twenty, and page three skips forty.
5. So the app needs only the number of the page. It looks simple, and it is in many apps.

### 6. One row leaves the list

**Picture:** Page 1: rows 1 to 20. The hotel, row 6, disappears: a payment that was cancelled. All rows move up. The doctor was row 21, and is row 20 now. Page 2 with OFFSET 20 starts at the payment after the doctor: Shop 4.

1. Miriam reads page one. The doctor is row twenty-one, the first row of page two.
2. At this moment, a hotel cancels a payment. Its row is on page one, and it leaves the list.
3. All rows below it move up by one. The doctor is row twenty now.
4. Miriam opens page two. The database skips twenty rows, and the doctor is one of them.
5. Page one is already on her phone, without the doctor. So she never sees this row.

### 7. One row comes two times

**Picture:** The other direction: a new payment at the top. All rows move down by one. The pharmacy, the last row of page 1, is the first row of page 2 too.

1. The other direction is a problem too. A new payment comes, and it goes to the top.
2. Now all rows move down by one. The pharmacy was the last row of page one.
3. On page two, it is there again, as the first row.
4. On a phone, this is only ugly. For a program that adds up money, it is an error.

### 8. Remember the row

**Picture:** A number: “row 20” with a cross, because it moves. A row: “13 March, 8:00, number 41” with a tick. The next question: give me 20 rows after this one.

1. So a position, such as row twenty, is a bad place, because it moves. What is a good one?
2. The row itself. Its time and its payment number stay the same when another row leaves.
3. So the app remembers the last row that it showed: the pharmacy, number forty-one.
4. Then it asks: give me twenty rows after this one.
5. This remembered row is called a cursor. It is the person with the green hat.

### 9. The question in SQL

**Picture:** The terminal: SELECT id, text FROM payments WHERE (paid_at, id) < ('2026-03-13 08:00', 41) ORDER BY paid_at DESC, id DESC LIMIT 20. The result: 40 Doctor, 39 Shop 4, 38 Shop 3.

1. In SQL, the question has no OFFSET. It has the time and the number of the last row.
2. The list goes from new to old. So the next rows are older, and the sign is: smaller than.
3. Emma cancels the hotel again, and then she asks for page two.
4. The first row is the doctor. Nothing is lost.
5. And a new payment at the top changes nothing here, because nobody counts from the top.

### 10. Why the time is not enough

**Picture:** Two rows with the same second: Pharmacy 41 and Doctor 40, both 13 March 8:00. Only the time: both are out, page 2 starts at 39. Time and number: 40 comes.

1. Why does Emma need the number too? Is the time not enough?
2. Look at the pharmacy and the doctor. Both payments have the same second.
3. With the time alone, the database gives only older rows. So the doctor is lost again.
4. With both, it first compares the time. Only when the time is equal, it compares the number.
5. The number is different for each row. So each row has one clear place.

### 11. What does it cost to skip?

**Picture:** The list of all payments: 1,000,000 rows. Page 1 reads 20 rows. Page 50 reads 1,000. Page 5,000 reads 100,000 and gives 20.

1. To count has a second problem. The support team has a list of all payments: one million rows.
2. Emma opens page five thousand. The database must skip nearly one hundred thousand rows.
3. But it cannot jump over them. It reads each one, counts it, and throws it away.
4. So it reads one hundred thousand rows to show twenty.

### 12. Emma measures it

**Picture:** Bars: page 1: 0.04 ms, page 50: 0.2 ms, page 5,000: 11 ms. All other numbers the same: 20 rows each.

1. Emma measures three pages. Each one gives twenty rows.
2. Page one takes zero point zero four milliseconds.
3. Page fifty takes zero point two.
4. Page five thousand takes eleven milliseconds. This is more than two hundred times as long.
5. For one person, this is still quick. But a program that reads all pages pays this price each time.

### 13. All pages together

**Picture:** A staircase: page 1 reads 20, page 2 reads 40, page 3 reads 60 ... page 500 reads 10,000. The sum: 2,505,000 rows read to show 10,000.

1. A nightly program copies five hundred pages, one after the other.
2. For page one, the database reads twenty rows, for page two, forty, and for page three, sixty.
3. For page five hundred, it reads ten thousand.
4. Together, this is two and a half million rows, to show ten thousand.
5. With a cursor, it reads ten thousand rows for the same work.

### 14. An index knows the order

**Picture:** An index as a sorted list with a way down: three levels. Question with a cursor: one way down to (21 January, 900021), then 20 rows along. Question with a number: no sign says “I am number 100,000”.

1. Why can the database not jump? It has an index, a sorted list with a quick way to each value.
2. Ask an index: where is the twenty-first of January? It goes down to this place in a few steps.
3. But no entry says: I am row one hundred thousand. An index knows the order, but no positions.
4. A cursor is a value. So the database goes down one time, and then it reads twenty rows.

### 15. Page five thousand in no time

**Picture:** Bars on one scale: OFFSET 11 ms, cursor 0.08 ms. Rows read: 100,000 and 20. Condition: the index has the same two columns, time and number.

1. Emma measures page five thousand again, now with the cursor.
2. It takes about zero point one milliseconds, and it reads twenty rows.
3. So it takes about as long as page one, and each later page does too.
4. For this, the index needs the same two columns as the order of the list: the time, and the number.

### 16. The price

**Picture:** A row of buttons: 1, 2, 3 ... 312: with a cross. Two buttons: back, next: with a tick. A search field.

1. A cursor has a price. The app cannot jump to page three hundred and twelve.
2. It can only go on, or go back, from a row that it knows.
3. But who wants page three hundred and twelve? People scroll on, or they search.
4. For a list with a search field and the word more, a cursor is enough.

### 17. Three rows for each shop

**Picture:** A new wish: the three largest payments of each of 2,500 shops. Way 1: read all, sort all, keep three. Way 2: for each shop go into the index and take three.

1. The same idea helps with another question: show the three largest payments of each shop.
2. Fernpay has two thousand five hundred shops. One way: read and sort all, and keep three for each.
3. The second way: take one shop, go into an index, and take three rows. Then take the next shop.
4. The word for this in SQL is LATERAL: ask this small question again for each shop.
5. For this, the index has the shop first, and then the amount.

### 18. It needs the right index

**Picture:** Three bars on one scale: read and sort all: 610 ms. LATERAL with the index: 18 ms. LATERAL with no index: 2,500 times 28 ms = 70 seconds, a bar that leaves the picture.

1. Emma measures both. To read and sort all takes about six hundred milliseconds.
2. With the small question and the index, it takes about eighteen.
3. But with no index, each small question reads the whole table, in twenty-eight milliseconds.
4. For two thousand five hundred shops, this is seventy seconds. So first look if the index is there.

### 19. Count, or remember

**Picture:** Two columns. Count (OFFSET): a row can be lost or come two times; a later page is slower; you can jump to a page. Remember (cursor): no row is lost; each page is quick; only back and next.

1. Look at both ways side by side.
2. When you count, a row can be lost, or it can come two times.
3. And each later page is slower than the one before.
4. When you remember the last row, each row that stays in the list comes one time.
5. And each page takes about the same time.

### 20. When is counting fine?

**Picture:** Three rows: a list of 200 rows that nobody changes: fine. A table with page numbers for a person who only looks: fine for the first pages. An export, a feed, money: cursor.

1. Is OFFSET always wrong? No. For a short list that nobody changes, it is simple and right.
2. It is also fine for the first pages of a list, when a lost row does no harm.
3. But for money, for a copy of all data, or for a list that grows all day, use a cursor.

### 21. Dos and don’ts

**Picture:** Two cards: Do and Do not, with three rows each.

1. Do sort by the time and the number, because then each row has one clear place.
2. Do send the last row with the next question, because its values do not move.
3. Do make an index in the order of the list, because then each page is one short way.
4. Do not count rows in a list that changes, because you can lose one with no error.
5. Do not compare only the time, because two rows can have the same second.
6. And do not test with a list that stands still, because there both ways look right.

### 22. The proof, and your turn

**Picture:** Miriam shows the phone at the reception: page 2, first row: Doctor, 40 euros. Your turn: search OFFSET or page= in one app, open a very high page, look at the time.

1. The new version is live. A hotel cancels a payment, and Miriam opens page two.
2. The first row is the doctor, and the reception sees the proof.
3. Now it is your turn. Search for the word OFFSET in a program of your own.
4. Then ask two questions: can this list move, and how slow is its last page?
