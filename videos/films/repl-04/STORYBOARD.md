# A copy is not a backup: storyboard

**Claim:** A copy follows each change, also a mistake. Only a backup with the stored log brings data back to the second before it.

**The idea:** Mia runs DELETE with no WHERE: 40,000 bank accounts are gone, and some milliseconds later the copy is empty too. A mirror and a photo album show one time, in steps 3 and 4, why. Then the film goes back: why Fernpay built a copy, how it follows the log, what the word saved waits for, and how the copy rescued a night in October, with two main databases for a moment. So the team believed that it is safe. Back in the afternoon, Mia takes the backup of two o'clock, plays the stored log up to one second before her DELETE, and puts only the lost rows back. Then she cares for the next time: a restore each Monday, and a login that cannot delete.

| Real thing | In the story |
|---|---|
| The copy | The mirror |
| The backup | The photo in the album |
| The stored log | The film from the photo until now |
| The chosen second | Stop the film before the cat comes |

## Where the comparison stops

1. From a photo, nobody can take a vase. From a backup, the real rows come back.
2. The clock in the consoles is the clock of the story. The databases of film.sh and promote.sh ran with a clock that was set to 14 December and 20 October 2026. How long things take was measured with the normal clock.
3. The pauses of the people are the story: eight minutes in the night, and the hour and a half of the afternoon.
4. All numbers are from PostgreSQL 18.7 in Docker on a Mac. All databases are on this one Mac, so the network between them costs nearly nothing. The twenty milliseconds of step 9 are an example, and the fifty payments are calculated: 1,000 : 20.
5. In step 8, the process of the database was killed. A loss of power was not tested. The third place, the memory of the copy, is described from the documentation: it helps when the program of the copy stops, and not when its full computer loses power.
6. In step 10, the cable to the copy was cut for the last payment, so that the loss is sure. With a good cable, 2 of 26,139 payments were lost in one of three tests (step 8).
7. The step from 9001 to 9034 is normal: PostgreSQL takes numbers in groups of about 32, and after such a change, the rest of the group is skipped.
8. To lock out in step 12 was done with the access list of the database (pg_hba.conf). In real life, switch the computer off or close its network, because then no program can go around it.
9. pg_rewind needs checksums in the data, and PostgreSQL 18 has them as its normal setting. If it fails, build a new copy.
10. Patroni and the managed database are described from their documentation. They did not run for this film.
11. About one minute in step 15 comes from archive_timeout = 60. It counts only while the files really arrive in the store. So watch the time of the last one.
12. In step 20, the seconds are measured with 1.5 GB and 356 MB of stored log on one Mac. The ninety gigabytes, the hundred megabytes in a second, the five minutes for the log and the time line of the afternoon are an example.
13. The payments go on while the bank accounts are away, because in this app, a payment does not read them.
14. A bank account that changed between the chosen second and the DELETE would be missing in the restored rows. Here, no change came in this second.
15. All names, amounts, account numbers and the company are invented.

## Steps

| Step | Title | View | About |
|---|---|---|---|
| 1 | The copy deleted them too |  | 36 s |
| 2 | Zero, and zero |  | 36 s |
| 3 | The mirror and the album |  | 32 s |
| 4 | The photo and the film |  | 36 s |
| 5 | What the copy is for |  | 35 s |
| 6 | The same change, two milliseconds later |  | 40 s |
| 7 | What does “saved” wait for? |  | 41 s |
| 8 | What is lost in a crash |  | 35 s |
| 9 | The price of the wait |  | 30 s |
| 10 | The main computer dies |  | 34 s |
| 11 | Two main databases |  | 31 s |
| 12 | Lock the old one out |  | 33 s |
| 13 | Who wakes up at night? |  | 33 s |
| 14 | The backup of last night |  | 34 s |
| 15 | The stored log |  | 35 s |
| 16 | Which second? |  | 23 s |
| 17 | One second before |  | 35 s |
| 18 | One second too late |  | 27 s |
| 19 | Only the lost rows go back |  | 38 s |
| 20 | How long does it take? |  | 33 s |
| 21 | A copy that is late on purpose |  | 32 s |
| 22 | Try your backup |  | 32 s |
| 23 | BEGIN, look, ROLLBACK |  | 33 s |
| 24 | Who may delete at all? |  | 38 s |
| 25 | All parts in one picture |  | 30 s |
| 26 | When you need no copy |  | 28 s |
| 27 | Dos and don’ts |  | 30 s |
| 28 | Six o’clock |  | 32 s |

Total: about 15:32.

### 1. The copy deleted them too

**Picture:** Mia in the sofa corner of the office, the laptop on her knees. Her screen, an editor for SQL with two lines: “DELETE FROM bank_accounts” and “WHERE shop_id = 7;”. Only the first line is marked in blue, and the button “Run” goes down. The answer: “DELETE 40000”, red. A speech bubble of a colleague who is not in the picture: “No panic, we have a copy!”. The screen “copy”: 0, red. A wall clock: 14:31; a small card “18:00: money to the shops”. Behind the scene: a vase falls from a small table before a mirror, and in the mirror the same vase lies broken in the same moment. Expected: “40,000 bank accounts”. Wrong: “two empty tables”. At the title, an open photo album slides beside the mirror; its photo shows the whole vase, green.

1. Mia wants to delete the bank account of one test shop.
2. Her command has two lines, and she runs only the first one.
3. The second line named the shop. So now, forty thousand bank accounts are gone.
4. No panic, says a colleague. We have a copy of the database!
5. They look at the copy. It is empty too.
6. And at six o’clock, a program must send each shop its money.
7. The topic is the difference between a copy and a backup.
8. In this video, you bring a table back to the second before a mistake.

### 2. Zero, and zero

**Picture:** The name card of Mia, and a small shop front with a card machine and the sign “40,000 x”. Then the console “main database, real”. First the full command, line by line: DELETE FROM bank_accounts, then WHERE shop_id = 7; the word WHERE lights up, and one single row of a small table gets a frame. Then the same command with only line 1: all rows get the frame and fall out. The real answer: DELETE 40000. Below: SELECT count(*) FROM bank_accounts; 0. Beside it, a second console “copy” with the same question: 0. Last, a badge at Mia: “on duty: may change the real database”, with a small yellow question mark.

1. Mia works at Fernpay. This company takes card payments for forty thousand shops.
2. DELETE takes rows out of a table. The word WHERE says which rows.
3. With no WHERE, it takes all rows. And this is what she ran.
4. The database gives no error, because the command is correct.
5. This is the main database. Each change goes there first.
6. The copy is a second database on another computer, with the same rows. It says zero too.
7. Why may Mia delete in the real database? She is on duty for repairs today. We come back to this.

### 3. The mirror and the album

**Picture:** A living room, soft 3D. A small table with a blue vase, and behind it a large mirror with the same vase in it. A cat walks along the table. The vase tips over; on the floor lie five pieces, and in the mirror the same five pieces, in the same moment. A hand points at the mirror: only pieces. Then a shelf beside the mirror with a photo album; it opens, and a photo with the date “yesterday” shows the whole vase, with a green frame.

1. Think of a blue vase on a small table, before a large mirror.
2. In the mirror stands the same vase, so you see it two times.
3. The cat pushes the vase down. In the same moment, it lies broken in the mirror too.
4. A mirror shows what is now. It cannot show what was before.
5. But on the shelf lies a photo album. In the photo of yesterday, the vase is whole.
6. So after an accident, you do not look into the mirror. You open the album.

### 4. The photo and the film

**Picture:** The same room, and each thing gets its sign at its word: mirror = “copy”, photo = “backup”. Then a small camera at the wall with a red light; a strip of film runs from the photo to now, with small pictures: new flowers in the vase, a book on the table, the cat, the pieces. The strip gets the sign “stored log”. A hand stops the strip at the picture with the cat, one before the pieces. Last, left the photo with a flat vase that nobody can take out, a small cross; right a file with the sign “backup”, and real table rows come out of it, a green tick.

1. The copy is the mirror. It follows each change, also a mistake.
2. A backup is the photo: all files of the database, as they were at one moment.
3. But after the photo, the day goes on. So a camera films the room, from the photo until now.
4. For a database, this film is the stored log. We come to it later.
5. To find the vase, you begin at the photo, play the film, and stop before the cat comes.
6. One thing is different. From a photo, you get no vase. From a backup, you get the real rows.

### 5. What the copy is for

**Picture:** A calendar page: “two years ago”. One computer with the PostgreSQL logo; its disk gets a crack, the screen goes dark, and the card machines of three shops show a red cross; a moon goes over the sky. Then a second, empty computer beside the first one. The terminal “the new computer”: pg_basebackup -h main -U sfz -D $PGDATA -R -c fast. At the word, “-h main” and “-D $PGDATA” light up. Files fly over, one after the other; the main computer goes on with small green payments; a stopwatch: 1.5 GB, 3 s. Then two small things in the new folder light up: an empty file standby.signal, and the line primary_conninfo = '... host=main ...'.

1. So why does Fernpay have a copy? Two years ago, its only database stood on one computer.
2. Its disk broke, and for a full night, no shop took a payment.
3. So Mia put a second computer beside it, still empty. One command builds the copy.
4. It takes all files over, and the main database goes on with its work.
5. In the test, one and a half gigabytes needed three seconds.
6. It also adds an empty file that says: you are a copy.
7. And it writes down the address of the main database.

### 6. The same change, two milliseconds later

**Picture:** Two computers: main and copy. Main has a long paper strip, the log: small boxes one after the other, a new one comes at the end. The strip also runs over to the copy, and there a small worker makes each change. In the console “main database”: INSERT INTO shops VALUES (40001, 'Flower shop'); in the console “copy” the row appears; a stopwatch: 2 ms. Then on the copy: DELETE FROM shops WHERE id = 40001; ERROR: cannot execute DELETE in a read-only transaction. Then a red box “DELETE, 40,000 rows” goes along the strip; the table on the copy gets empty; the stopwatch: 16 ms. Beside it a human eye with “some seconds”.

1. New changes come in all the time, so the files alone are not enough.
2. A database writes each change into its log: a list on the disk, and it grows at the end.
3. The copy gets this log, and makes the same changes in the same order, for ever.
4. Mia adds a flower shop to the main database. Two milliseconds later, the copy has it too.
5. The copy takes changes only from this log, and refuses all others.
6. A DELETE goes the same way. In the test, all rows were gone there after sixteen milliseconds.
7. A person needs some seconds to see a mistake, so the copy is always quicker.

### 7. What does “saved” wait for?

**Picture:** A card machine in a shop: “Saved”. Then a way with five stations, from left to right, each one lights up at its word: 1 memory of main, 2 disk of main, a cable, 3 memory of the copy, 4 disk of the copy, 5 a question on the copy sees it. A small blue entry “payment 30” goes from station to station. Before the way: a bracket around two changes, “transaction”, closed by the word COMMIT. At the sixth sentence, a green flag “saved” can stand at each of the five stations; small labels: off, local, remote_write, on, remote_apply. Last, the flag stands at station 2, and the cable and the copy get grey: “comes later”.

1. For each payment, a shop gets the word saved. What is true at this moment?
2. Changes that belong together are a transaction. COMMIT ends it, and then comes the word saved.
3. The entry of the payment in the log begins in the memory of the main database.
4. Then it goes to the disk there, and through the network into the memory of the copy.
5. Then it goes to the disk of the copy, and at the end, a question there can see it.
6. PostgreSQL can say saved at each of these five places. You choose it with one setting.
7. Normally, it waits for the disk of the main database, and not for the copy.

### 8. What is lost in a crash

**Picture:** The console “test on a laptop”: four small programs send payments, a counter runs. A red flash: the main database is killed. Three rows of a table, one after the other. Row 1, flag at “memory of main”: the database starts again; 334, 2,153 and 1,617 payments are missing, red. Row 2, flag at “disk of main”: starts again; 0, 0, 0, green. Then the main computer goes up in smoke, and only the copy is left. Row 3, flag at “disk of main”, looked at on the copy: 0, 2, 0; the 2 is red. Row 4, flag at “disk of the copy”: 0, 0, 0, green.

1. Mia tests it. Four programs pay without a pause, and she kills the main database in the middle.
2. First, saved means: in its memory. The crash empties it, and up to two thousand payments are gone.
3. Then, saved means: on its disk. After a new start, no payment is missing.
4. But what if this computer is gone, and only the copy is left?
5. In one of three tests, two payments were missing there. Saved came before they were sent.
6. Last, saved means: also on the disk of the copy. Now, no payment is missing there.

### 9. The price of the wait

**Picture:** Two bars, “one payment”: 0.17 ms with the flag at the disk of main, 0.25 ms with the flag at the disk of the copy; a small label “both on one Mac”. Then two cities on a flat map with a cable: “there and back: 20 ms”. A row of 50 small boxes fills one second, and a card “one connection: 50 payments in a second”. Then the copy goes dark: the card machine turns and turns, a red hourglass. Then two copies; one is dark, the other one answers, green. Last, the sign of Fernpay: one copy, the flag at the disk of main, and a small yellow card “the last payments can be lost”.

1. So why does not each team wait for the copy? Because it costs time.
2. The copy can be in another city, for example twenty milliseconds there and back.
3. Then one connection can save at most fifty payments in a second.
4. And if the copy is off, each payment waits until somebody helps.
5. So careful teams have two copies, and wait for the quicker one.
6. Fernpay has one copy, and does not wait. So the last payments are in danger.

### 10. The main computer dies

**Picture:** Night, a clock: 03:12, 20 October. The table payments on main: 9001, shop 12, 30; then 9002, shop 300, 75 with the word “saved”. The entry of 9002 stands at the start of the cable and does not go. Then the main computer goes dark. The console “copy”: INSERT: ERROR: cannot execute INSERT in a read-only transaction. A phone rings on a bedside table; the clock goes to 03:20. Then the console: SELECT pg_promote(); t; Time: 103.504 ms. The sign “copy” turns into “new main database”. The next payment: 9034, shop 41, 20; a small label: “PostgreSQL skips some numbers here”. A bar of 8 minutes: nearly all of it is “a person”, a thin line is “the database”.

1. One night in October, at twelve minutes past three, the main computer dies.
2. A shop just got the word saved, for seventy-five dollars. The copy does not have this payment.
3. Now no shop can take a payment. The copy runs, but it refuses each change.
4. The phone wakes Mia up. She needs eight minutes to be sure what happened.
5. Then she runs one command on the copy: from now on, you are the main database.
6. A tenth of a second later, it is ready. The programs get its address, and shops take payments.

### 11. Two main databases

**Picture:** The clock: 03:45. The old computer gets light again; over it a speech bubble “I am the main database”. A small program still has its old address on a note. A card machine: 60 dollars. Two consoles side by side, “old main database” and “new main database”. Left the rows 9001, 9002, 9034 shop 88, 60. Right the rows 9001, 9034 shop 41, 20. The two rows with 9034 get a red frame at the same moment. Two strips of the log go apart like a fork in a road, and between them a red cross.

1. At a quarter to four, the old computer starts again.
2. Its database still thinks that it is the main one. And one program still has its address.
3. So it saves sixty dollars of shop eighty-eight, with the number ninety thirty-four.
4. But the new main database used this number too, for twenty dollars of shop forty-one.
5. One number, and two payments. Each database has its own log now, and no log has both.
6. This is the worst moment of such a night.

### 12. Lock the old one out

**Picture:** A list with two lines: “1 lock the old one out”, “2 let the copy take over”; Mia did it in the other order, an arrow shows it, red. The old computer behind a closed gate: a program knocks and gets: no entry. Then the two lists of payments side by side; two rows stay that only the old one has: 9002, shop 300, 75 and 9034, shop 88, 60. In the console “new main database” they get the new numbers 9035 and 9036, green. Then the terminal “old computer”: pg_rewind: servers diverged at WAL location 0/6009B50; its own last piece of the log is cut off, and its strip joins the new one. The sign: “copy”.

1. So the order is important. First lock the old one out, and then let the copy take over.
2. To lock out means: switch the computer off, or close its network.
3. Mia does it late, so she compares the payments of both databases.
4. Two payments are only on the old one. She puts them into the new one, with new numbers.
5. Only then, a tool makes the old database a copy of the new one.
6. The tool throws away what only the old one has. So do this repair before.

### 13. Who wakes up at night?

**Picture:** A small watcher program beside each database, and between them a key with a clock: 30 s. Main holds the key and winds the clock again and again. Main goes dark; the clock runs to 0; the copy takes the key and becomes main, green. The old computer comes back with no key: its gate stays closed. A card “Patroni, from its documentation”. Then a cloud with a plug: “managed database: built in”. Then the office of Fernpay in October: the team claps, a banner “We are safe”. At the last sentence, two cards: “a computer breaks”, a green tick; “a person makes a mistake”, a red cross.

1. A program can do most of this alone. A known one is Patroni.
2. The main database holds a key that lives for thirty seconds, and renews it all the time.
3. If it dies, the key ends, and the copy takes it. With no key, no database may take changes.
4. Many managed databases in the cloud have such a change built in.
5. After that night, the team at Fernpay said: we have a copy, we are safe.
6. They were safe from a broken computer, but not from a mistake.

### 14. The backup of last night

**Picture:** The office again, the clock: 14:35, 14 December. Two consoles with 0, small. A moon with “02:00”: a program takes all files of main to a third computer, the store: a closed box with the sign “backup, 02:00”. The same command pg_basebackup as before, but no line goes on from main to this box. Then an empty computer, “restored database”: the files go in, it starts: SELECT count(*): 40000, green. Then the row of shop 12: DE9502800012. Beside it the clock 10:15 with the change of this morning: DE9900000012. The old account gets a red frame; an arrow with coins goes to a wrong bank.

1. Back to the afternoon, and to zero bank accounts.
2. Each night at two, a program takes all files of the main database to another computer, the store.
3. This is the backup. The command is the same as for the copy, but these files follow nobody.
4. On an empty computer, Mia starts a database from these files. All accounts are there!
5. But she looks at shop twelve. This morning, it changed its bank account.
6. The backup is from two o’clock, so it has the old account. The money goes to the wrong place.

### 15. The stored log

**Picture:** The strip of the log on main, cut into pieces with numbers; an old piece on the left falls into a paper basket: “the disk is not endless”. Then a second way: each full piece goes as a file to the store, beside the box “backup, 02:00”: 000000010000000000000009, 16 MB. A clock of 60 seconds: a half-full piece also goes. Then a red flash on the main computer, and in the store a short gap at the end: “at most about one minute”. Last the picture of the album: the box gets a photo, the row of files gets a strip of film.

1. So she also needs each change since two o’clock. All of them were in the log.
2. But a database throws old pieces of its log away, because its disk is not endless.
3. So Fernpay has one more setting. Each full piece of the log goes to the store, beside the backup.
4. A piece has sixteen megabytes. In a quiet time, it goes there after one minute, also half empty.
5. So if the main computer burns, and the copy too, only about one minute is lost.
6. This is the stored log: the film that begins at the photo.

### 16. Which second?

**Picture:** A time line of the day: 02:00, 10:15, 14:31, 14:45. Mia writes on a note: “about half past two?”. The terminal “the store”: pg_waldump and the name of a piece. Many short grey groups of entries run by, one group is long and red: 40000 x DELETE, transaction 811. Its last line: COMMIT 2026-12-14 14:31:08.124922 UTC. The seconds light up. On the time line a red flag at 14:31:08, and a green flag just before it at 14:31:07. Small grey dots of payments stand left and right of them.

1. Where must she stop? Mia only remembers: about half past two.
2. The stored log knows it better. A tool prints its entries, with the time of each COMMIT.
3. Most transactions have few changes. One has forty thousand deletes. This is hers.
4. Its COMMIT came at fourteen thirty-one, and eight seconds.
5. So the last good second is fourteen thirty-one, and seven.

### 17. One second before

**Picture:** Three computers: main with payments that go on; the store; an empty one, “restored database”. A hand wants to put the backup onto main: a red stop sign. The files go to the empty one. In its folder appear: an empty file recovery.signal, the line restore_command = 'cp /store/log/%f %p', and the line recovery_target_time = '2026-12-14 14:31:07+00'. It starts; the pieces of the log come in, one after the other; shop 12 gets its new account; then the big red entry comes, and the worker stops before it. The real message: recovery stopping before commit of transaction 811; and pausing at the end of recovery. The console: count 40000, and shop 12: DE9900000012, both green.

1. Never put a backup over the real database. It still takes payments, and these are right.
2. Mia takes an empty computer, and puts the files of the backup there.
3. An empty file says: restore. Two lines say where the stored log is, and when to stop.
4. The database starts, and makes the changes of the stored log.
5. Then the large transaction comes. Its COMMIT is later than the chosen second, so it stops.
6. Now it waits, and Mia can look. Forty thousand accounts!
7. And shop twelve has its new account, from this morning.

### 18. One second too late

**Picture:** The same strip with the red entry at 14:31:08. Mia sets the flag to 14:31:09. The worker goes over the red entry: count 0, red. An arrow back is crossed out; the files of the backup must come again, a round arrow to the start. Then the other try: the flag at 14:00:00; the worker stops early, 40000, and a payment of 14:31:05 is not there yet. Mia moves the flag to 14:31:07, and the worker goes on from there, green. A card: “rather too early”.

1. What if she stops one second after the mistake? Mia tries it.
2. The count is zero. The restored database made the mistake again.
3. A log goes only forward. So she must begin again, with the files of the backup.
4. Then she tries half an hour too early. All accounts are there, but the last changes are missing.
5. So choose a second that is rather too early. From there, you can go on.

### 19. Only the lost rows go back

**Picture:** Main and the restored database side by side. An arrow “swap them?”: on main, 500 payments since 14:31:08 light up, and they are not in the restored one; the arrow gets a red cross. Then a file with 40,000 lines comes out of the restored database: COPY bank_accounts TO STDOUT. On main, a small grey extra table “back” takes it in: COPY 40000. Then the command: INSERT INTO bank_accounts SELECT * FROM back ON CONFLICT (shop_id) DO NOTHING; rows fall over, two places are full already: shop 300 and 301, typed at 14:45. The answer: INSERT 0 39998. Then count on main: 40000, green, and on the copy: 40000, green.

1. Is the restored database the new main database now? No, because people paid after the mistake.
2. Five hundred payments came in since then, and they are only in the real one.
3. So only the lost rows go back. Mia writes the restored accounts into a file.
4. On the main database, she loads this file into an extra table.
5. Then one command takes each row whose shop has no account now.
6. Two shops saw an empty page, and typed their account again. Their new rows stay.
7. So it puts in all rows but two. The main database has forty thousand again, and the copy too.

### 20. How long does it take?

**Picture:** A stopwatch beside three boxes, the test on the Mac with 1.5 GB: “files: 1.2 s”, “stored log: 1.9 s”, “rows back: 0.3 s”. Then the real store of Fernpay: 90 GB, and a thin cable with “100 MB in a second”; the sum under it: 90,000 : 100 = 900 s = 15 min. Then a time line of the afternoon: 14:31 the DELETE, 14:55 the second is found, 15:00 to 15:15 the files, to 15:20 the stored log, 15:41 the rows are back. The 20 minutes of the computer are blue, the 50 minutes of people are grey. At 18:00, a small flag: “money to the shops”. Last, two empty cards with a question mark: “how long can we wait?”, “how much may we lose?”.

1. In a test with one and a half gigabytes, all steps together need less than four seconds.
2. But the real database has ninety gigabytes, and the files come through the network.
3. With one hundred megabytes in a second, they need fifteen minutes.
4. Then the stored log of the day needs five more minutes.
5. In all, seventy minutes go by: twenty for the computer, and fifty for search and talk.
6. So ask two questions before the bad day: how long can we wait, and how much may we lose?

### 21. A copy that is late on purpose

**Picture:** A third computer beside main and copy, with a large clock on it: “1 h”. The entries of the log come in at once and lie in a tray; each one gets its clock. The red entry “DELETE, 14:31:08” lies in the tray with “15:31:08”. The clock: 14:40. The console “late copy”: SELECT count(*): 40000, green; then SELECT pg_wal_replay_pause(); a pause sign. Beside it the other end: nobody looks until 15:31, and the table is empty, red. Last, two cards: “one more computer”, and “at night: one hour behind”.

1. Is there a quicker way? Some teams have one more copy, one hour late on purpose.
2. It gets the log at once, but makes each change only one hour later.
3. Nine minutes after the mistake, Mia looks there in a test. Still forty thousand accounts.
4. She must stop this copy now. One hour after the mistake, it makes the same mistake.
5. The price is one more computer, and somebody must see the mistake in time.
6. So it helps quickly, but it does not replace the backup.

### 22. Try your backup

**Picture:** A calendar of Fernpay with two years of green ticks “backup made”, and an empty row “tried”. Then the store: the box and the row of pieces 08, 09, 0A; a hand takes piece 09 away. The check of the box: backup successfully verified, green. The restore runs, and stops at the hole: FATAL: recovery ended before configured recovery target was reached, red. Then a calendar with a sign on each Monday: an empty computer, the restore, and a note with three lines: “bank accounts: 40000”, “newest payment: 06:59”, “time: 20 min”. At the last sentence, the first line is 0, and a phone rings.

1. Mia was lucky today. In two years, nobody at Fernpay ever tried a backup.
2. In a test, she takes one piece of the stored log away, and restores.
3. The files of the backup are right, but the restore stops with an error at the hole.
4. Only a full restore shows such a hole. So now, a program does it each Monday.
5. It counts the bank accounts, looks for the newest payment, and writes down the time.
6. If one of the three is wrong, it calls a person.

### 23. BEGIN, look, ROLLBACK

**Picture:** The console “test database”. Line by line, with the real answers: BEGIN; BEGIN. DELETE FROM bank_accounts; DELETE 40000. The number lights up red. A glass wall around the change: outside, a second console still counts 40000. ROLLBACK; ROLLBACK. SELECT count(*): 40000, green. Then again BEGIN; DELETE FROM bank_accounts WHERE shop_id = 7; DELETE 1, green; COMMIT. Last, a coffee cup on the desk of Mia and an open BEGIN: a program that wants to change the same row waits: ERROR: canceling statement due to lock timeout.

1. And the mistake itself? Mia tries a better way, in a test database.
2. First she writes BEGIN. It opens a transaction, and until COMMIT, nobody else sees her change.
3. Then she makes the same mistake. The answer: DELETE forty thousand.
4. She wanted one. So she writes ROLLBACK, and the database takes all of it back.
5. Again, now with both lines: DELETE one. This is the right number, so she writes COMMIT.
6. But do not drink a coffee in between. Who wants to change the same rows must wait for you.

### 24. Who may delete at all?

**Picture:** Mia in a hurry, and a note “BEGIN” falls behind the sofa. Then her login card: “read only”. The console as mia: DELETE FROM bank_accounts; ERROR: permission denied for table bank_accounts, with a green shield. Then a short script, and a second person beside it, a green tick of the colleague; the login of the script is a small card “only for repairs”. In the script one line lights up: IF n <> 1. Run with the forgotten WHERE: ERROR: stopped: 40000 rows. Last the table shops with lines from payments and from bank_accounts to it: DELETE FROM shops; ERROR: update or delete on table "shops" violates foreign key constraint "bank_accounts_shop_id_fkey". The table bank_accounts stands beside it with no line to it.

1. A person in a hurry forgets BEGIN too. So now, the login of Mia can only read.
2. The same DELETE gives an error: permission denied.
3. For a repair, she writes a small script, and a colleague reads it before it runs.
4. The script counts. If it is not one row, it stops, and the database takes all back.
5. The table of the shops was safe already, because payments and accounts point to their shop.
6. This rule is a foreign key: nobody can delete a row that another row points to.
7. But no row points to a bank account. So nothing stopped her.

### 25. All parts in one picture

**Picture:** One map: in the middle the main database with its log; on the right the copy; below the store with the backup of 02:00 and the pieces of the stored log; on the left below the restored database. Each way lights up at its word: a payment to main, into the log; log to the copy; log pieces to the store, all files at two to the store. Then a crack in main: the sign “main” goes to the copy, a gate before the old one. Then main whole again, a red entry: store to the restored database, a stop before the red entry, and a small green arrow with rows back to main.

1. Now all parts in one picture. Each change goes into the log of the main database.
2. From there, the log goes two ways. The copy makes each change at once.
3. The other way goes to the store with the backup, and waits there.
4. A computer breaks: lock it out, and the copy takes over.
5. A person makes a mistake: take the backup and the stored log, and stop one second before.
6. Then only the lost rows go back.

### 26. When you need no copy

**Picture:** Two columns. Left “copy”: a small tool for the own team, a moon, and “a night of repair is fine”; the copy gets grey. Right “backup”: three sizes of databases, small, middle, large; all have a box beside them, green. Then the page of a managed database with a button “Restore to point in time”; behind it a new database comes up beside the old one, and a small arrow with rows between the two has a hand on it: “you”.

1. You do not always need a copy. For a small tool of your team, a night of repair is fine.
2. But you always need a backup, also for the smallest database.
3. A managed database makes backups for you, and has a button: restore to a point in time.
4. It gives you a new database beside the old one. The lost rows, you bring back yourself.
5. So press it one time before you need it.

### 27. Dos and don’ts

**Picture:** Two cards: Do with three rows, and Do not with two rows.

1. Do store the log beside the backup, because without it, you lose all changes since the night.
2. Do restore a backup each week and count, because a hole is silent until you need it.
3. Do lock the old computer out first, because two main databases cost more than a short pause.
4. Do not call a copy a backup, because it makes each mistake a moment later.
5. Do not restore over the real database, because it has the payments since the mistake.

### 28. Six o’clock

**Picture:** The sofa corner of step 1, evening light, the clock: 18:00. The program for the money runs: shops with no bank account: 0, green; coins go to shop 12, to the new account. Then 18:05: the script of step 24 on the screen of Mia, with the WHERE; a colleague nods; the console “main database, real”: NOTICE: deleted: 1 row, and 39999. The console “copy”: 39999, green. Behind the scene again: the mirror with an empty place, and beside it the open album. Your turn: an empty computer, a backup box, and a counter with a question mark.

1. It is six o’clock. The program sends the money, and no shop is without a bank account.
2. Shop twelve gets its money at the new place.
3. Only the test shop is left. Mia runs her script, now with both lines: deleted, one row.
4. The copy has one account less too. This time, it is right.
5. Now it is your turn. Restore your last backup on an empty computer, and count one table.
6. If this does not work today, it will not work on the bad day.
