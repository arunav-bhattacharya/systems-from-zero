# One safe step in the database: storyboard

**Claim:** A look before a write can be out of date. So let a unique rule decide, in one step: insert, or do nothing.

**The idea:** One payment message comes two times, and two workers look at the same moment. Two doormen with one list show one time, in steps 3 and 4, a check that two people pass. Then the film stores the message as a document, opens it, and finds it among a million. Two workers show the gap between look and write. A unique rule closes it, ON CONFLICT makes it friendly, a condition lets a status go only forward, and MERGE gets its own place.

| Real thing | In the story |
|---|---|
| The two workers | The two doormen |
| The table | The list |
| The same message two times | Two people with the same invitation |
| The unique rule | A list with one line for each number |

## Where the comparison stops

1. Two doormen can talk to each other. Two workers on two computers cannot, and only the database sees both.
2. The times of steps 9 and 13 are made long on purpose, with a pause of some tenths of a second. In real life, the gap has some milliseconds.
3. The inbox with one million documents is made for this lesson: 500 of them have the field repeat. All outputs are real runs in PostgreSQL 18 on Linux.
4. A unique rule protects the table. If the program also calls another company, this call needs its own protection, for example a number for each request.
5. The names, the shops and the amounts are invented.

## Steps

| Step | Title | View | About |
|---|---|---|---|
| 1 | One coffee, two payments |  | 37 s |
| 2 | The check is there |  | 23 s |
| 3 | Two doors, one list |  | 25 s |
| 4 | At the same moment |  | 24 s |
| 5 | A message is a document |  | 24 s |
| 6 | Open it with an arrow |  | 21 s |
| 7 | Find it among a million |  | 29 s |
| 8 | Look, then write |  | 16 s |
| 9 | Two workers |  | 22 s |
| 10 | The gap |  | 19 s |
| 11 | One line for each number |  | 26 s |
| 12 | Insert, or do nothing |  | 27 s |
| 13 | Two workers again |  | 23 s |
| 14 | News for the same payment |  | 27 s |
| 15 | Only forward |  | 22 s |
| 16 | One job, three changes |  | 26 s |
| 17 | Not for two at once |  | 20 s |
| 18 | Both ways on one time line |  | 18 s |
| 19 | When is looking first enough? |  | 19 s |
| 20 | Dos and don’ts |  | 35 s |
| 21 | One coffee, and your turn |  | 17 s |

Total: about 8:21.

### 1. One coffee, two payments

**Picture:** Daniel at the counter of a café, with a phone: two payments for coffee, 4.50 and 4.50, together 9.00. Behind the scene: one shelf with one place and the label 77. Two clerks stand before it at the same moment, and each one puts a cup on it. Two cups, in red. At the title, the place has a frame for one cup only, in green, and the second clerk reads “is there already”.

1. Daniel buys a coffee, and he pays with his phone. It costs four euros fifty.
2. But the app shows two payments. He pays nine euros, and he drinks one coffee.
3. The card company sent one message two times, because the first answer got lost.
4. The program looks first if it knows a message. Two workers looked at the same moment.
5. Both saw nothing, so both wrote the payment.
6. The topic is one safe step in a database: insert, or do nothing.
7. In this video, you store a message as a document, and you let the database stop the second one.

### 2. The check is there

**Picture:** Max, a round portrait. The table: two rows with the same uid 77, 450 and 450. Beside it, two lines of code: 1. look for 77, 2. if nothing is there, write.

1. Max is a developer at Fernpay, the payment app. He finds two rows with the number seventy-seven.
2. He looks at the code. First, it searches for the number. Only if nothing is there, it writes.
3. So the check is there, and each test is green. In the test, one message comes after the other.
4. How can two rows pass this check?

### 3. Two doors, one list

**Picture:** A party in a house with two doors. At each door stands a doorman. Between them lies one guest list. A guest comes: the doorman looks at the list, the name is not there, he writes it, and the guest goes in.

1. Think of a party in a house with two doors. At each door stands a doorman.
2. Each invitation is good for one person. Both doormen share one list with the numbers that are in.
3. Guest seventy-seven comes. The doorman looks at the list, writes the number, and opens the door.
4. Later, somebody comes with a copy. The number is on the list, so the door stays closed.

### 4. At the same moment

**Picture:** The same house. Two people with the number 77 come to both doors at the same moment. Both doormen look: not on the list. Both write. Two people are inside. Then the cure: the list has one line for each number, and a second name does not fit.

1. But now both people come at the same moment, one at each door.
2. Both doormen look at the list. Seventy-seven is not there. Both write it, and both open the door.
3. Nobody made a mistake. But between the look and the pen, the list changed.
4. What if the list has only one line for each number? Then the second pen finds no place.

### 5. A message is a document

**Picture:** A message in JSON: uid 77, amount 450, and one month later a new part: risk with score 91. A table with fixed columns needs a change each time. A column of the type jsonb takes the message as it is.

1. Look at such a message. It is a document: names with values, such as amount, four hundred fifty.
2. The amount is in cents. Next month, the company adds a new part, the risk of the payment.
3. A table with fixed columns needs a change for each new part.
4. So Max stores the document as it is, in one column. In PostgreSQL, its type is jsonb.

### 6. Open it with an arrow

**Picture:** body -> 'risk' gives {"score": 91}. body -> 'risk' ->> 'score' gives 91 as text. Then: as text, '91' is larger than '100'. As numbers, it is not.

1. How does he get one value out? With an arrow.
2. The short arrow opens a part, such as risk. The long arrow takes the last value out, as text.
3. Text is not a number. As text, ninety-one is larger than one hundred: nine comes after one.
4. So first make a number of it, and then compare.

### 7. Find it among a million

**Picture:** An inbox with 1,000,000 documents. The question: which ones have repeat: true? Without an index: all are read, 13,794 blocks. An index like at the end of a book: a word, and the pages. With it: 507 blocks, 500 documents.

1. How many messages come two times? The card company marks them in the document.
2. The inbox has one million documents. Without an index, the database opens each one.
3. You know the index at the end of a book: a word, and the pages where it stands.
4. PostgreSQL has such an index for documents, called GIN: a field, and the rows that have it.
5. Now the database opens only five hundred documents, and these are the ones that Max wants.

### 8. Look, then write

**Picture:** One console. SELECT count: 0. INSERT. SELECT count: 1. All green.

1. Back to the two payments. Max plays one worker, step by step.
2. He looks for seventy-seven: zero rows. He writes it. He looks again: one row.
3. If the message comes again now, the check stops it. This is what the test sees.

### 9. Two workers

**Picture:** Two columns with a time line. A looks at 0.0 s: 0. B looks at 0.1 s: 0. A writes at 0.3 s. B writes at 0.4 s. The table: two rows with 77, 900 cents.

1. In production, two workers take the messages. So Max starts two, one tenth of a second apart.
2. The first worker looks, and it sees zero rows. The second one looks, and it sees zero too.
3. Then the first one writes, and the second one writes as well.
4. Two rows, nine hundred cents. This is the coffee of Daniel.

### 10. The gap

**Picture:** A time line: look, gap, write. A second look falls into the gap. Shorter code makes the gap smaller, and never zero. Two computers with two locks: they do not see each other.

1. Between the two steps is a gap. What you saw can be old when you write.
2. Quicker code makes this gap smaller, but never zero.
3. And a lock in the program does not help, because the two workers are on two computers.
4. So who sees both? Only the database.

### 11. One line for each number

**Picture:** The table messages with a rule: uid PRIMARY KEY. First INSERT: 1 row. Second INSERT: ERROR: duplicate key.

1. So the rule must be in the database: each number can be there only one time.
2. For this, the number becomes the primary key of the table. You know it: a primary key is unique.
3. Max writes the message two times. The second time, he gets an error, and the table has one row.
4. Daniel is safe now. But an error is a bad answer for something that is normal.

### 12. Insert, or do nothing

**Picture:** INSERT ... ON CONFLICT (uid) DO NOTHING. The answer: INSERT 0 0: zero rows, no error.

1. PostgreSQL has better words for this: on conflict, do nothing.
2. Max sends the same message again. No error comes. The answer says: zero rows.
3. With zero rows, the program knows: this message was here before. It can say thank you, and stop.
4. With one row, it saves the number and the payment together: both, or none of them.
5. Look and write are one step now, and no gap is between them.

### 13. Two workers again

**Picture:** Two columns. A inserts and does not finish yet. B inserts the same number: it waits one second. A finishes. B gets: 0 rows. The table: one row.

1. Does it hold with two workers? The first one writes, and it does not finish at once.
2. The second one writes the same number. Now it does not get an answer. It waits.
3. When the first one has finished, the second one gets its answer: zero rows.
4. One row, one payment. The database put the two workers in a line.

### 14. News for the same payment

**Picture:** Two messages for 77: open, then paid. INSERT ... ON CONFLICT (uid) DO UPDATE. The row goes from open to paid.

1. Now a new case. Here, seventy-seven is the number of the payment, and two messages have it.
2. The second message is no copy. It has news: first a payment is open, and then paid.
3. Then do nothing is wrong, because the news gets lost.
4. So Max writes: on conflict, do update. A new number is inserted, and a known one is changed.
5. People call this an upsert: update and insert in one step.

### 15. Only forward

**Picture:** The messages come in the wrong order: paid, then open. Without a condition, the row goes back to open, in clay. With WHERE status = 'open': 0 rows, the row stays paid.

1. But messages can come in the wrong order. First paid, and then a late open.
2. Then a simple update turns the payment back, and a paid coffee looks unpaid.
3. So the update gets a condition: only if the old status is still open.
4. Max sends the late message. Zero rows are changed, and the payment stays paid.

### 16. One job, three changes

**Picture:** A table with the total of each shop. Source: the sales. Blue Cafe: 450 must become 1,350: update. Corner Bikes: new: insert. Old Shop: no sales: delete. Book Corner: right, no change. One statement: MERGE 3.

1. Each night, another job makes a table right: the total of each shop.
2. One total is old, one shop is new, and one shop has no sales any more.
3. So the job must update one row, insert one row, and delete one row.
4. The command MERGE does this in one statement. It has one rule for each case.
5. A total that is right already stays as it is.

### 17. Not for two at once

**Picture:** Two workers with MERGE and the same new number. A: 1 row. B: ERROR: duplicate key. Then two cards: ON CONFLICT for messages, MERGE for one job alone.

1. Can MERGE also stop the second coffee? Max tries it with two workers.
2. Both see a new number, so both want to insert. The second one gets an error.
3. So MERGE is for one job that works alone.
4. And for messages that can come at the same moment, use on conflict.

### 18. Both ways on one time line

**Picture:** Two time lines. Above: look, look, write, write: two rows, clay. Below: one step, wait, 0 rows: one row, green.

1. Look at both ways on one time line.
2. Before: look and look, then write and write. Two rows.
3. After: one worker writes. The other one waits, and gets zero rows.
4. The work is the same. Only the place of the decision is new: the database.

### 19. When is looking first enough?

**Picture:** Three rows: one worker alone: fine. A form that tells a name is taken: fine as a hint, but the rule stays in the table. Money, orders, tickets: one step.

1. Is it always wrong to look first? No. If only one worker writes, and nobody else, it is enough.
2. It is also good as a hint: this name is taken. But the rule in the table must stay.
3. For money, orders and tickets, let the database decide in one step.

### 20. Dos and don’ts

**Picture:** Two cards: Do and Do not, with three rows each.

1. Do give each message a number from the sender, because then you know a copy.
2. Do make this number unique in the table, because only the database sees all workers.
3. Do look at the number of changed rows, because zero means a copy, or a message that came too late.
4. Do not look first and then write, because another worker can write between the two.
5. Do not let a late message turn a status back, because messages can come in the wrong order.
6. And do not compare numbers as text, because nine is larger than seventy there.

### 21. One coffee, and your turn

**Picture:** Daniel at the counter. One payment: 4.50. Your turn: search your code for a find that is followed by a save. Question: is a unique rule in the table?

1. Daniel buys a coffee again. The message comes two times, and the app shows one payment.
2. Now it is your turn. Search your code for a place that looks first, and then writes.
3. Then open the table, and ask: which rule stops the second one?
