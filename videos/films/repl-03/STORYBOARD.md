# A copy that is behind: storyboard

**Claim:** A copy of a database is always a little behind, and nobody promises how much. So read your own change only from a copy that has it already.

**The idea:** Ivo pays 50 dollars, his page says zero, and he pays again. Rosa finds the cause: the payment goes to the main database, and the page reads from a copy that is three seconds behind. Two televisions with a series show one time, in steps 6 and 7, what goes wrong and which sentence helps. Then she puts a copy behind on purpose, sees the zero, and looks at the positions of both databases. She measures why a copy falls behind: a large change, and a long report. Three simple ideas have a price: ask main, one minute, and let the payment wait. Then the position 41 goes with Ivo as a token. The same rule cures the second surprise, a balance that comes and goes. The third one, a refund with no payment, needs one log. At the end, Ivo and others get their money back.

| Real thing | In the story |
|---|---|
| The main database | The studio that sends the new episodes |
| Copy A and copy B | Two televisions |
| Position 41 | Episode six |
| The token | The sentence: I have seen episode six |
| Wait, or ask the main database | Wait for episode six, or go to a television that has it |

## Where the comparison stops

1. In the series, a new episode comes each evening. In a database, the next change can come after a millisecond, and the copy has it mostly after some milliseconds.
2. The positions 38 to 41, 51 and 52 are small numbers for the head. A real position counts the bytes of the log and looks like 0/16742E90. One payment makes more than one entry; the token is the end of the log after its COMMIT.
3. All numbers of the tests are from PostgreSQL 18.7 in Docker on a Mac, with one processor and 700 MB of memory for each database. Your numbers are different.
4. Twenty pages for each payment is an example. The test of step 3 has 8 clients that pay and 16 that read without a pause, so the main database is full.
5. The times 17:05:10 and 17:05:50 are the times of the story, and they are typed into the test table.
6. The setting of step 8 counts from the time of the COMMIT on the main database. PostgreSQL calls it recovery_min_apply_delay, and people also use it for a special copy that helps after a wrong delete.
7. In step 13, the copy waits only when a clean-up removes rows that the report still needs. The thirty seconds are the normal value of max_standby_streaming_delay. In step 15, this limit is switched off (-1).
8. In step 16, one copy is asked. With two copies, both must be in the list (synchronous_standby_names), or the page can read from the other one.
9. The program of step 18 asks for the position in a question of its own, after the COMMIT. Other payments can come in between. Then the token is a bit higher, and the page waits a bit longer, but it is never wrong. In 11 of 10,000 quiet payments, the end of the log was 24 bytes after the payment, and the copy did not get there without a new change. Then the limit helps.
10. WAIT FOR LSN is described from the documentation of PostgreSQL 19. It did not run for this film.
11. After a change of the main database (a failover), old tokens need care: the new main database can have another log from some position on. The lesson on failover has this case.
12. All names, amounts and the company are invented.

## Steps

| Step | Title | View | About |
|---|---|---|---|
| 1 | 50 dollars, and the page says zero |  | 36 s |
| 2 | Two payments, 40 seconds apart |  | 31 s |
| 3 | Why Cityline has copies |  | 35 s |
| 4 | The log, and a position in it |  | 42 s |
| 5 | Paid, before the copy has it |  | 34 s |
| 6 | You have seen episode six |  | 36 s |
| 7 | One sentence helps |  | 30 s |
| 8 | Three seconds behind, on purpose |  | 29 s |
| 9 | Pay, look, zero |  | 26 s |
| 10 | What a real position looks like |  | 31 s |
| 11 | The clock that runs when nobody pays |  | 36 s |
| 12 | Behind a large change |  | 31 s |
| 13 | Behind a long report |  | 48 s |
| 14 | First idea: ask the main database |  | 26 s |
| 15 | Second idea: one minute |  | 29 s |
| 16 | Third idea: the payment waits |  | 29 s |
| 17 | The position goes with Ivo |  | 36 s |
| 18 | Wait, but not for ever |  | 47 s |
| 19 | The balance comes and goes |  | 32 s |
| 20 | Never below what you saw |  | 35 s |
| 21 | A refund with no payment |  | 41 s |
| 22 | One log for what belongs together |  | 42 s |
| 23 | Give the money back |  | 48 s |
| 24 | All parts in one picture |  | 25 s |
| 25 | When an old value is fine |  | 24 s |
| 26 | Dos and don’ts |  | 37 s |
| 27 | Ivo on the platform again |  | 29 s |

Total: about 15:25.

### 1. 50 dollars, and the page says zero

**Picture:** Ivo on the platform, the phone and his travel card in his hands. The screen: “Paid: 50 dollars”, green. He taps on “My card”: “Balance: 0 dollars”. He loads 50 again: “Paid”. The train comes; in the train the screen says “Balance: 100 dollars”. Behind the scene: two round station clocks side by side. The left one jumps to a new time. The right one still shows the time from before, in red. Expected: “50 dollars”. Wrong: “0 dollars”. At the title, a small ticket with the number 41 lies before the right clock. The clock turns until it shows 41 too, and the ticket gets green.

1. Ivo stands on a platform, and his train comes in two minutes.
2. He loads fifty dollars on his travel card, and the app says: paid.
3. He opens the page of his card. The balance is zero.
4. So he loads fifty dollars again. In the train, the page says one hundred.
5. Both payments were right. But the page showed the balance from before the first one.
6. The topic is a copy of a database that is a little behind.
7. In this video, you put a copy behind on purpose, and you repair the page with one small value.

### 2. Two payments, 40 seconds apart

**Picture:** Rosa, a round portrait with her name. A short message at the help desk: “I paid two times. Ivo”. Then the console “main database”, the table payments. SELECT id, card, amount, at FROM payments WHERE card = 7; the two real rows, one after the other: 9001, 7, 50, 17:05:10 and 9002, 7, 50, 17:05:50. A bracket between the times: 40 s. A small thumb on a phone at each row. Last, the screen of Ivo again: “Balance: 0 dollars”, red.

1. Rosa is a developer at Cityline, the company of this app.
2. The next morning, the help desk has a message from Ivo: I paid two times.
3. Rosa looks into the table of the payments. Each payment has one row.
4. Card seven belongs to Ivo. It has two rows of fifty dollars, forty seconds apart.
5. Did a program send one payment two times? No. He tapped two times.
6. He paid again because his page said zero. Where did this zero come from?

### 3. Why Cityline has copies

**Picture:** One database in the middle. From the left one small green card “payment”, from the right 20 small blue cards “page”. All go into the one database, and it gets hot; the payment stands at the end of the line. A card “test on a laptop”: payments in a second: alone 4,659; with readers on the same database 462, red; with the readers on a copy 4,864, green. Then the picture opens: the main database on the left, copy A and copy B on the right, all with the same rows. The payment goes to main. The pages go to a load balancer, and it gives them to A and B in turn.

1. Cityline has two million cards. For each payment, people open about twenty pages.
2. Can one database do all of it? Rosa tests this on her computer.
3. Alone, the database saves more than four thousand payments in a second.
4. When many pages read there too, it saves less than five hundred.
5. So Cityline has three databases with the same rows. One takes all changes: the main database.
6. The other two, copy A and copy B, only answer questions.
7. A page asks a load balancer, and it sends the question to one of the two copies.

### 4. The log, and a position in it

**Picture:** The main database with a long paper strip, the log: small boxes one after the other, numbered 36, 37, 38. At the word, 39 and 40 come, each with a grey name of another rider. Then 41: “card 7: + 50”, blue. Below, copy A with the same strip, and a mark that stands at 38: “done up to 38”. The entries 39, 40, 41 are on their way, one after the other. At the last sentence, the row of card 7 in copy A: balance 0.

1. How does a copy get a new payment? The main database writes a log.
2. A log is a list on the disk. Each change goes to its end, and nobody changes an old entry.
3. Each entry has a position, like the number of a line in a book. The last one is thirty-eight.
4. Two other people pay: thirty-nine and forty. Then Ivo pays, and his entry is forty-one.
5. The main database sends the log to each copy. The copy makes the same changes, in the same order.
6. At this moment, copy A has made all changes up to thirty-eight. It is three changes behind.
7. So on copy A, the balance of Ivo is still zero.

### 5. Paid, before the copy has it

**Picture:** A time line with three rows: app, main database, copy A. The payment goes from the app to main; entry 41 goes into the log on the disk; at once “saved” goes back, and the phone says “Paid”. Only then the entry starts on its way to copy A. Between “Paid” and the arrival a yellow gap with a question mark. Below, a second way, grey: main waits for the copy; the copy is gone, a cross, and the phone turns for ever. Last, a small room “test” with only one database: no gap.

1. Why does the app say paid, when copy A does not have the payment?
2. The main database writes the entry into its own log, on its own disk. Then it says: saved.
3. It does not wait for the copies. This is called asynchronous.
4. The reason is a bad day. If a copy is slow or off, people can still pay.
5. The price is a gap. The app says paid, and the copy does not have the payment yet.
6. The team tested the page with only one database. So nobody saw this gap.

### 6. You have seen episode six

**Picture:** A living room in the evening, a television: “Episode 6”. On the sofa a young woman; a man in a hat falls off a bridge on the screen. The next evening, the living room of her friend: the television there has a list with five episodes, and 6 is missing. On the screen the same man in the hat opens a door and smiles. She points at the screen, and a question mark stands over her head.

1. Think of a series with a new episode each evening. At home, you watch episode six.
2. The man with the hat falls off a bridge, and he is dead.
3. The next evening, you are at the home of a friend. This television has only five episodes yet.
4. You press play, and the dead man opens a door and smiles. For you, the story went back.
5. Is the television broken? No. All that it shows is right, up to episode five.
6. You go home, and the man is dead again. Your television and the one of your friend do not agree.

### 7. One sentence helps

**Picture:** The same room. A speech bubble: “I have seen episode 6”. Her friend looks at the list: 5. Two ways light up: an hourglass beside the television until “6” comes, green; or the way back to the first home with the television that has 6. Then the lines between the two worlds: the studio that sends new episodes = main database; two televisions = copy A and copy B; episode 6 = position 41. At the last sentence, the picture stops: a card with 50 dollars in the hand of Ivo, and a small cross on the television.

1. One sentence helps: I have seen episode six. Now your friend knows what you need.
2. You two wait until number six is there. Or you go to a television that has it already.
3. The studio that sends the episodes is the main database. The two televisions are its two copies.
4. Episode six is your position. So take only a copy that is as far as you are.
5. One thing is different. Nobody pays because of an old episode, but Ivo paid fifty dollars.

### 8. Three seconds behind, on purpose

**Picture:** The laptop of Rosa with a sign “test on a laptop”. Three databases with the PostgreSQL logo: main, copy A, copy B. The console “copy A”: ALTER SYSTEM SET recovery_min_apply_delay = '3s'; and SELECT pg_reload_conf(); then SHOW recovery_min_apply_delay, the real answer 3s. At copy A, the new entries come in and lie in a waiting tray with a clock of 3 s; then each one goes into the table. At the last sentence, a red sign at the tray: “only for a test”.

1. Rosa wants to see the fault with her own eyes, in the three databases on her computer.
2. All are PostgreSQL. Here, a copy is only some milliseconds behind, and nobody can see this.
3. So she opens the console of copy A, and gives it a setting: make each change three seconds later.
4. Each entry of the log still arrives at once. But it waits there for three seconds.
5. Do this only in a test, because it makes the fault larger.

### 9. Pay, look, zero

**Picture:** Two consoles side by side: “main database” and “copy A”. In main the payment: BEGIN; INSERT INTO payments (card, amount) VALUES (7, 50); UPDATE cards SET balance = balance + 50 WHERE id = 7 RETURNING balance; COMMIT; the real answer: 50. A clock starts. At 1 s, in copy A: SELECT balance FROM cards WHERE id = 7; the answer: 0, red. The clock goes to 4 s, the same question: 50, green. Below a time line: paid at 0, look at 1, the copy has it at 3.

1. In the main database, she pays fifty dollars for card seven. The new balance is fifty.
2. One second later, she asks copy A for the same balance. Zero.
3. Three seconds later, copy A says fifty.
4. So this was the evening of Ivo. His copy was three seconds behind, and he looked after one second.
5. No program reported an error. This is the first surprise: your own change is not there.

### 10. What a real position looks like

**Picture:** The two consoles again. Main: SELECT pg_current_wal_insert_lsn(); the real answer 0/16742E90. Copy A, in the second after the payment: SELECT pg_last_wal_replay_lsn(); the answer 0/16742E68. The two values stand one above the other, and the last two signs light up: 90 and 68. A small scale: copy A is smaller, so something is missing, red. Then both values turn into the small numbers of the story: 41 and 38.

1. How can a program see this? It asks both databases for their position.
2. The real position is a longer value, and it looks like this.
3. It counts the bytes of the log, so it only grows.
4. The main database gives the end of its log, just after the payment.
5. Copy A gives the position up to which it has made the changes. Its value is smaller.
6. Smaller means: something is missing here. In our story, we stay with forty-one and thirty-eight.

### 11. The clock that runs when nobody pays

**Picture:** The console “copy A” without the setting: SELECT now() - pg_last_xact_replay_timestamp(); one second after a payment: 1.1 seconds. An empty street, nobody pays, a clock turns. Ten seconds later the same question: 11.2 seconds, red. Below, the two real positions of main and copy A: both 0/167430D8, a green equals sign. Then a small program with a clock writes the time into one row of main, each second; the row goes through the log to copy A, and there its age stands: 1.0 s, and with the three seconds: 4.0 s.

1. How many seconds is a copy behind? Many teams ask the copy for the age of its last change.
2. Rosa tries it, now with no extra wait. One second after a payment, the answer is one second.
3. Then nobody pays for ten seconds. She asks again: eleven seconds.
4. Is the copy eleven seconds behind? No. Both positions are equal, so nothing is missing.
5. Better: a small program writes the time into one row of the main database, each second.
6. This row comes to the copy through the log. Its age there tells you how far the copy is behind.

### 12. Behind a large change

**Picture:** Two bars of a test. First, quiet: 400 small dots, payments, go from main to copy A; a stopwatch: 6 ms for the middle one. Then a command on main: UPDATE cards SET balance = balance; 2,000,000 rows. In the log, a long grey block of entries; a small blue entry “payment” stands behind it. Copy A has one worker who takes one entry after the other. The stopwatch for the blue one: 2 seconds, red. The real lines: longest 291 ms, 1,652 ms, 2,036 ms.

1. How far is a real copy behind, with no extra wait? Rosa measures it.
2. In a quiet time, half of the payments are on the copy after about six milliseconds.
3. Then she changes all two million cards with one command.
4. Now each payment stands in the log between many other entries.
5. The copy makes one change after the other. So a payment waits until all before it are done.
6. In the slowest of three tests, one payment came only after two seconds.

### 13. Behind a long report

**Picture:** Copy A with a large card “report: all cards, 6 s”. Inside main: a changed row in two versions, an old grey one and a new one; a broom takes the old one away, and this clean-up goes into the log as an entry. At copy A, the entry “clean up” stands in front of the report and waits; the payments stand behind it, red. The report ends, all go on: 3.6 s. Then the same with a report of 60 s: a clock runs to 30, and the report gets a red cross: ERROR: canceling statement due to conflict with recovery. The real lines: copy A longest 30,197 ms, copy B longest 11 ms.

1. And at five o’clock, what happened to Ivo? In this minute, a report ran on copy A.
2. A report reads many rows, and it wants to see them as they were at its start.
3. When a row changes, PostgreSQL keeps the old version for a while, and cleans it up later.
4. This clean-up also comes to the copy in the log. But the report there still needs the old rows.
5. So the copy waits with the clean-up, and with all payments behind it.
6. With a report of six seconds, one payment came after more than three seconds, like the one of Ivo.
7. With a longer one, it waits for thirty seconds. Then it stops the report with an error.
8. So nobody promises how far a copy is behind: some milliseconds, or half a minute.

### 14. First idea: ask the main database

**Picture:** The card of Ivo’s page with a switch for its question: it goes to main now, and the answer is 50, green. Then the numbers of step 3 again, now as two bars: payments in a second, 4,659 alone, and 462 with the readers. One after the other, more pages move over to main: “my card”, “my trips”, “my tickets”, and the bar of the payments gets shorter. The two copies stand there with nothing to do.

1. How can the page be right? The first idea: this page always reads from the main database.
2. No change is missing there, so the answer is right.
3. But in the test with many readers, it saved far fewer payments.
4. For one page, this is fine. But people can change something on nearly each page.
5. Then all of them read from the main database, and the copies have nothing to do.

### 15. Second idea: one minute

**Picture:** A clock of 60 seconds beside the page. For 60 s the question goes to main, then it goes to copy A. Two rows of a time line. Row one, a normal day: the copy had the payment after 6 ms; the rest of the minute is grey: “main works for nothing”. Row two, a report of 80 s with no limit for the wait: at 61 s, the page asks copy A. The real line: second 61: main 50, copy A 0, red.

1. The second idea: one minute on the main database after a payment, and then a copy again.
2. But why one minute? Somebody guessed it, and a clock does not know where the copy is.
3. Rosa switches the limit of thirty seconds off, and starts a report of eighty seconds on copy A.
4. After sixty-one seconds, the page asks copy A, and the balance is still zero.
5. And on a normal day, one minute is far too long.

### 16. Third idea: the payment waits

**Picture:** The time line of step 5 again. Now main sends entry 41 to copy A, and “Paid” waits until copy A shows the payment. Two green bars: 2 ms before, 3 ms now. On the console, as a small card: synchronous_commit = remote_apply. Then the report on copy A comes: the phone of a rider turns: 19.7 s, red. Then copy A goes dark: the phone turns, no end.

1. The third idea: the app says paid only when the copy shows the payment.
2. PostgreSQL can do this, with two settings.
3. In a quiet time, it takes three milliseconds and not two.
4. But beside a report of twenty seconds on the copy, one payment waited until its end.
5. And when the computer of the copy is off? Then no payment ends, until somebody helps.
6. So each payment depends on a copy now. Cityline does not want this.

### 17. The position goes with Ivo

**Picture:** The question on a large card: “how many seconds?” is crossed out, and below comes “does this copy have position 41?”. Then the way, each arrow at its word: the payment goes to main, “saved”; the program asks SELECT pg_current_wal_insert_lsn(); main answers 41. The answer to the phone: “Paid”, with a small ticket “41” in the corner. The ticket lies in the phone beside the card of Ivo. Then Ivo taps on “My card”, and the ticket goes with the question. The name over the ticket: “token”.

1. Rosa asks another question. Not how many seconds, but: does this copy have the payment of Ivo?
2. When the payment is saved, the program asks the main database: where does your log end now?
3. At forty-one. So each copy at forty-one or later has his payment.
4. The phone gets two things: the word paid, and the forty-one.
5. When Ivo opens the page of his card, the app sends the forty-one with it.
6. A small value that goes with each question is called a token.
7. It is the sentence from before: I have seen episode six.

### 18. Wait, but not for ever

**Picture:** An editor with the code of the page, in Java, one block at each sentence: while (!ready(token)) { if (waited() > 200) return balance(main, card); Thread.sleep(10); } return balance(copy, card); Beside it copy A with its mark: 38, 39, 40, 41, and a small clock: 10, 20, 30 ms; at 41 the way to the copy opens, green. Then the other case: the mark stays at 38, the clock reaches 200 ms, and the way goes to main, 50, green. Then the real result of the program, for 1,000 payments and 3 s behind: no token: 1,000 old balances; with the token: 0, and 1,000 times from main. Last a card “PostgreSQL 19, from its documentation”: WAIT FOR LSN '...' WITH (TIMEOUT '200ms', NO_THROW); two answers: success, timeout.

1. Now the page has a token. The program asks copy A: are you at forty-one or later?
2. If yes, it reads the balance there. If no, it waits ten milliseconds, and asks again.
3. But a copy can be half a minute behind. So the wait needs an end: two hundred milliseconds.
4. After that, the program reads from the main database. So the balance is right each time.
5. Why two hundred? A normal copy is ready much sooner, and for a person, this wait is short.
6. Copy A is three seconds behind. Rosa pays one thousand times, and looks at once each time.
7. With no token, all one thousand balances are old. With the token, not one.
8. Since version nineteen, PostgreSQL has its own command for this wait, with a limit.

### 19. The balance comes and goes

**Picture:** The wife of Ivo on a sofa, her own phone, the same travel card on the screen. Behind her the load balancer with copy A (41) and copy B (38). Look 1 goes to A: 50, green. Look 2 goes to B: 0, red. Look 3 to A: 50. Look 4 to B: 0. The real lines: copy_a: 50, copy_b: 0, copy_a: 50, copy_b: 0. Under each look the position: 41, 38, 41, 38, and an arrow that goes back in red. In the corner, small, the two televisions.

1. The second surprise comes to a person who changed nothing.
2. The wife of Ivo sees the same card in her own app. She opens the page: fifty dollars.
3. She opens it again: zero. Once more: fifty.
4. The load balancer gave her first look to copy A, and the second one to copy B.
5. Copy A was at forty-one, and copy B only at thirty-eight. So for her, time went back.
6. It is the evening with the two televisions. She has no token, because she paid nothing.

### 20. Never below what you saw

**Picture:** Each answer of a page now has a small corner with a position. Look 1: 50, corner 41; the ticket 41 falls into her phone. Look 2: the ticket goes with the question; copy B shows 38, a closed gate; the program goes on to copy A, 41, the gate opens: 50, green. Then a scale with two tickets: 41 from a payment, 45 from a look; the larger one stays. Two names appear, each at its word: “read your writes”, and “monotonic reads”.

1. But she has seen something. So each answer must bring a token too.
2. It is the position of the copy that answered: forty-one. The app keeps the highest one.
3. At her second look, copy B is at thirty-eight. So the program may not use it.
4. It waits a moment, asks another copy, or asks the main database. She sees fifty again.
5. So one rule is enough for both: never use a copy that is below your token.
6. To see your own change is called read your writes. To never go back is called monotonic reads.

### 21. A refund with no payment

**Picture:** The page of the help desk with two lists. Two main databases: “payments” and “refunds”, each with its own log and its own copy. A rider loads 20 dollars; the payment goes into the first log. One second later, a program writes a refund of 20 into the second log. The copy of the payments is 3 s behind, the copy of the refunds is quick. The page: refunds: 301, payment 9013, 20; payments: (0 rows), red. Three seconds later the payment comes. Last: one single log with the payment at 51 and the refund at 52, and a copy that takes 51 first.

1. The third surprise is for the help desk. A rider loads twenty dollars on a card that is blocked.
2. One second later, a program gives the money back. This is a refund.
3. Cityline keeps payments in one database and refunds in another one. Each has its own copy.
4. The copy of the payments is three seconds behind, and the other one is quick.
5. So the page shows a refund of twenty dollars. But the payment for it is not there.
6. With one log, this cannot happen. The payment stands first, so each copy makes it first.
7. But two databases have two logs, and no log knows how far the other one is.

### 22. One log for what belongs together

**Picture:** The refunds table moves into the main database of the payments. The log: 51 payment of 20, 52 refund of 20. Copy A, 3 s behind, looked at each 0.4 s; the real lines in three groups: “0 payment, 0 refund”, “1 payment, 0 refund”, “1 payment, 1 refund”. The line “0 payment, 1 refund” stands beside it, crossed out: never. Then the log as a row of boxes: a mark cuts it at one place, all on the left is there, no hole. Last, four main databases as columns: all boxes of card 7 fall into the same one.

1. So Rosa puts the refunds into the same database as the payments. Now one log has both.
2. Copy A is still three seconds behind, and she looks many times.
3. First she sees nothing. Then she sees the payment, and later the payment with its refund.
4. She never sees a refund alone. The copy has the first part of the log, and no hole in it.
5. This is called a consistent prefix, because a prefix is a first part.
6. A very large company needs many main databases. Then all rows of one card go into the same one.
7. And a token counts for one log only. A page that reads from two logs needs two tokens.

### 23. Give the money back

**Picture:** The row of Ivo: two payments of 50, balance 100. A key on each payment: “key a”, “key b”, both different, so both pass. Then the console “main database” with the real query and its two rows: card 7, 50, 9001, 9002, 00:00:40 and card 88, 20, 8101, 8102, 00:00:50. Two mails go out: “We saw two payments. Do you want one back?” with two buttons, yes and no. Ivo taps yes. In the payments of card 7 comes a new row: refund 50; the two old rows stay. Balance: 50, green.

1. Now the page is right. But Ivo still has fifty dollars too much on his card.
2. An idempotency key is a name for one tap. If a phone sends this tap two times, it counts once.
3. It does not help here. Ivo tapped again, so his second payment has a key of its own.
4. The fault was in the page. So Cityline must repair the harm, and not only for Ivo.
5. Rosa searches for the same card and the same amount two times in two minutes, in that evening.
6. She finds two cards. But maybe one person wanted to pay two times.
7. So no program takes a payment away. Cityline asks: do you want one of them back?
8. Ivo says yes. His refund is a new row, and the old payments stay.

### 24. All parts in one picture

**Picture:** One map: the phone with the ticket 41, the program of the page, the load balancer, main with its log up to 41, copy A and copy B with their marks. The way of one payment lights up, and then the way of one look, each at its word: pay to main, 41 back to the phone; look with 41; copy at 38, a small hourglass of 200 ms; copy at 41, answer; or the way to main.

1. Now all parts in one picture. The payment goes to the main database.
2. The phone gets position forty-one as a token.
3. Each look takes the token with it. Is a copy at forty-one? Then it answers.
4. Is it behind? Then the program waits for a moment, or it asks the main database.
5. The answer brings its own position, and the phone keeps the higher one.

### 25. When an old value is fine

**Picture:** Two columns. Left, green: a list of stations, the page of prices, a report of last month; a small label “2 s old: fine”. Right: “my card after I paid”, “free seats”, with a ticket 41 on them. Then the simplest way: the payment from step 9 with its answer “balance: 50”; this 50 goes straight to the phone, with no second question, green. A second page of the app is open beside it and still has a question mark.

1. You do not need a token on each page. A list of stations may be two seconds old.
2. A report of last month may be old too, because nobody has just changed it.
3. Or show the balance that the payment brought as its answer. This is the simplest cure.
4. But it helps only on this one page. For the next look, you need the token.

### 26. Dos and don’ts

**Picture:** Two cards: Do and Do not, with three rows each.

1. Do send the position with each look, because a clock does not know how far a copy is.
2. Do put an end to each wait, because a copy can be behind for a long time.
3. Do put a payment and its refund into one log, because a copy keeps the order of one log only.
4. Do not test with one database only, because then you never see the gap.
5. Do not run long reports on a copy that your pages read, because the payments wait behind them.
6. Do not say that people made a mistake, because your page showed them an old value.

### 27. Ivo on the platform again

**Picture:** The platform of step 1. Ivo taps: “Paid: 50 dollars”; the small ticket 41 lies in the corner of the screen. He opens “My card”. The right station clock shows 38, turns to 41, the ticket gets green. The screen: “Balance: 50 dollars”, green. The train comes, and he gets in. Below, small, the result of the program of step 18: token: 0 old balances. Your turn: an app with three buttons “Save”, and behind each one the next page with a question: main or copy?

1. Some weeks later, Ivo stands on the platform again. He loads fifty dollars. Paid.
2. He opens the page of his card. The copy is behind, so the page waits for a moment.
3. Then it says fifty dollars. He puts the phone away, and his train comes.
4. Now it is your turn. List the pages that people open right after they save something.
5. For each page, look which database it reads. Is it a copy? Then this page needs the token.
