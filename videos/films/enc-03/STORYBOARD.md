# Old and new programs on the same data: storyboard

**Claim:** An old program that writes a full record back deletes each field that it does not know. So change only your own field, and move data in steps that fit the old and the new program.

**The idea:** Edith saves the telephone number of her daughter, and it goes away two times. Olivia finds the cause: the settings page reads the full document, knows two of its three fields, and writes two back. She repeats it with one small program, and counts how many numbers go in a rolling update. Two cures: change only your own field, or keep what you do not know. Then the phone gets a column of its own, while the app stays open. A city with two bridges shows the way one time, in steps 12 to 14. Then come five steps: add, write both, fill and count, read behind a switch, take away. On the way, an ALTER of one millisecond stops all pages for seven seconds, and a limit helps.

| Real thing | In the story |
|---|---|
| The phone in the document | The old bridge |
| The column phone | The new bridge beside it |
| Old and new copies of the program | Cars with old and new maps |
| The switch | The sign that sends the cars back |
| Take the phone out of the document | Take the old bridge away, last |

## Where the comparison stops

1. A car uses one bridge. In the steps two to four, each change must go into both places, or one of them is old.
2. Names, numbers and times of Edith are invented. The numbers begin with 01632 960: in Britain, they are kept for films and examples.
3. Ten days between two releases, three minutes for each copy and five seconds for the question are examples. The eighteen minutes are 6 x 3.
4. The six copies of step 7 are a program with a dice: each change goes to one of six copies by chance. Real load balancers often send one person to the same copy for some time.
5. The times are from PostgreSQL 18.7 in Docker on a Mac, with 1 GB of memory: 500,000 customers, a table of 50 MB. The test with ten million customers has 1,002 MB.
6. With 500,000 customers, one statement fills the column in 0.5 to 0.6 s, and the slowest save waited 0.3 to 0.5 s. So the trap is small for a small table, and large for a large one.
7. Version 2 of the library Jackson stops with an error at an unknown field. Many programs switch this check off, and in version 3, it is off from the start.
8. After the limit of two seconds, a page can still wait up to two seconds. A shorter limit is possible, and then you need more tries.
9. In step 21, the number without its first zero is an example of a fault. In the lab, nobody made it.
10. The story of Knight Capital is from the order of the SEC, release 34-70694. The order also names other causes.
11. The data of step 23 can be copied back from the column. Then the way back is the same five steps in the other direction.

## Steps

| Step | Title | View | About |
|---|---|---|---|
| 1 | The telephone number that goes away |  | 36 s |
| 2 | One customer, two programs |  | 40 s |
| 3 | Who saved last? |  | 28 s |
| 4 | Read all, change one, write all |  | 33 s |
| 5 | One round, and the number is gone |  | 27 s |
| 6 | Why both run at the same time |  | 45 s |
| 7 | How many numbers go? |  | 45 s |
| 8 | Change only your own field |  | 28 s |
| 9 | Two taps at the same moment |  | 35 s |
| 10 | Keep what you do not know |  | 45 s |
| 11 | A place of its own |  | 39 s |
| 12 | The old bridge and the traffic |  | 28 s |
| 13 | Both are open |  | 36 s |
| 14 | First more, then less |  | 32 s |
| 15 | Step one: a new column |  | 41 s |
| 16 | One millisecond, and nobody can read |  | 40 s |
| 17 | A limit for the wait |  | 33 s |
| 18 | Step two: write both places |  | 33 s |
| 19 | Step three: fill the old rows |  | 45 s |
| 20 | Count before you go on |  | 31 s |
| 21 | Step four: read the new place |  | 37 s |
| 22 | Off after five seconds |  | 31 s |
| 23 | An old switch with a new meaning |  | 39 s |
| 24 | Step five: take the old place away |  | 39 s |
| 25 | Five steps, and the way back |  | 32 s |
| 26 | When a short stop is fine |  | 27 s |
| 27 | Dos and don’ts |  | 36 s |
| 28 | Edith, some weeks later |  | 29 s |

Total: about 16:30.

### 1. The telephone number that goes away

**Picture:** Edith in her armchair at the window, the phone in her hand. The screen: “My daughter: 01632 960142”, and a small line “Saved”. A small calendar goes from Monday to Tuesday, and the place for the number is empty. She types it again, “Saved”; the calendar goes to Thursday, empty again. Behind the scene: two people at two typewriters copy the same letter. The form of the older one has one line less. In the copy, the line with the telephone number is missing, in red. Expected: “Number stays”. Wrong: “Number is gone”. At the title, the older one changes only one word in the letter and leaves all other lines. The telephone number is there, in green.

1. Edith is retired. In her payment app, she saves the telephone number of her daughter.
2. It is for an emergency. The page says: saved.
3. The next day, it is gone. She types it again, and two days later, it is gone again.
4. No program reports an error. But an older one writes the same data, and does not know the number.
5. The topic is a change that two versions of a program must survive, an old one and a new one.
6. In this video, you find the lost number, and you move data while all people use the app.

### 2. One customer, two programs

**Picture:** Olivia, a round portrait with her name. Then the table customers with one row: id 42, name Edith, settings {"lang": "en", "text": "normal"}. A small counter: 500,000 rows. The document opens like a card: lang: en, text: normal, each at its word. From the left comes the profile page (team of Olivia), from the right the settings page (another team); both have an arrow to the same card. At the last sentence, a third field slides into the card: phone: 01632 960142, and a small label “new since Monday” at the profile page.

1. Olivia is a developer at Fernpay, the company of this app. It has five hundred thousand customers.
2. The database keeps one row for each of them. Edith is customer forty-two.
3. One column of this row is a document: a text with named fields that the database can read.
4. The field for the language says English. The field for the size of the letters says normal.
5. Two programs write this document. The settings page changes the language and the letters.
6. It belongs to another team. The profile page belongs to the team of Olivia.
7. On Monday, her team made it new. Since then, it also writes a third field: the phone.

### 3. Who saved last?

**Picture:** The terminal with the table of changes for customer 42, four rows, one at each sentence: Mon 10:02 profile page, with the phone. Tue 16:40 settings page, {"lang": "en", "text": "large"}, no phone, red. Tue 18:15 profile page, with the phone. Thu 09:30 settings page, no phone, red. In the two red rows, an empty place stands where the phone was.

1. Fernpay writes each change into a second table, with the time and the program. Olivia looks at it.
2. On Monday morning, the profile page saved the number. It is in the document.
3. On Tuesday, Edith made the letters larger, on the settings page. After this, the phone is gone.
4. In the evening, she typed the number again. On Thursday, the same again.
5. But the settings page does not know this field. How can it delete it?

### 4. Read all, change one, write all

**Picture:** An editor with the old code of the settings page, in Java: record Settings(String lang, String text) {} then Settings s = json.readValue(stored, Settings.class); then s = new Settings(s.lang(), "large"); then save(json.writeValueAsString(s)); Each statement lights up in blue at its sentence. Beside it the document with three fields; it goes through a mask with two holes, “lang” and “text”; the phone stays outside and gets grey.

1. Olivia opens the code of the settings page.
2. It has a class with two fields: the language, and the size of the letters.
3. The program reads the full document of the customer, and it fills this class.
4. The phone has no place in the class. Many programs are told to ignore a field like this.
5. So no error comes. The program changes the letters, and writes the class back as the document.
6. Two fields go in. The old document had three, and the new one takes its place.

### 5. One round, and the number is gone

**Picture:** The terminal. Olivia types ./gradlew -q :flow:demo -Pmain=sfz.enc.l03.demo.SaveDemo -Pargs="old". The real output, three lines, one at each sentence: before: {"lang": "en", "text": "normal", "phone": "01632 960142"}, reads: Settings[lang=en, text=normal], after: {"lang": "en", "text": "large"}. The phone in the first line gets red at the third one. Then the name as a small card: “full record written back”.

1. Is this really the cause? Olivia runs the same code on her own computer.
2. Before, the document has the language, the letters and the phone.
3. The old program reads two of the three.
4. After that, the letters are large, and the phone is gone.
5. This is the fault: it writes the full record back.
6. An old program that does this deletes each field that it does not know.

### 6. Why both run at the same time

**Picture:** First a calendar of two weeks with two rows: profile page, a green flag on the first Monday; settings page, a flag on Thursday of the next week. The ten days between them get a red band: “old and new”. Then one program as a card with six small copies, all grey. A clock: 10:00, 6 old. 10:03, the first copy stops, and comes back in blue. 10:06, the second. 10:09: 3 old, 3 new, a small freeze. 10:18: 6 new. A phone taps again and again, and each time another copy answers.

1. Why does an old program run beside a new one at all?
2. First, each team has its own day for a new program. We call this a release.
3. The settings page gets its release ten days after the profile page. So for ten days, both write.
4. Second, one program runs in six copies, so that the app still works when one computer breaks.
5. All six at the same moment? Then the app stops for some minutes.
6. So one copy stops, and it comes back with the new program. Then comes the next one.
7. With three minutes for each copy, this takes eighteen minutes. It is called a rolling update.
8. In this time, a tap can go to an old copy or to a new one.

### 7. How many numbers go?

**Picture:** Six copies, three grey (old) and three blue (new). A dice decides the way of each change. Then a square of 100 small phones. After change 1, half of them get red: 50. After change 2, half of the rest: 75. Then a jump to change 5: three green ones are left. Below, the real line of the demo: 3 of 6, 50.4%, 74.7%, 96.6%. At the last sentence a small room “test” with six blue copies: 0%, a green tick, and a question mark.

1. Now the settings page gets its new program too, one that knows the phone.
2. A careful team stops in the middle for a day. So three of the six copies are old.
3. Edith changes her letters. Three of six: with a chance of one half, an old copy gets it.
4. So when each customer makes one change, half of the numbers are gone.
5. After two changes, only a quarter is left. After five, it is one of thirty-two.
6. Olivia plays five changes with ten thousand customers. About ninety-seven percent go away.
7. And the test before the release? There, only new programs ran. So it did not find the fault.
8. A release is not one moment. It takes time, and the data must survive this time.

### 8. Change only your own field

**Picture:** The console of the database. Olivia types: UPDATE customers SET settings = jsonb_set(settings, '{text}', '"large"') WHERE id = 42; Three parts light up, each at its word: settings = the document, '{text}' = the field, '"large"' = the new value. Beside it the document card: only the field text opens, normal goes out, large comes in. The phone does not move, and gets a green tick.

1. How can the old program leave the phone alone? It does not write the full document any more.
2. It sends one command to the database: in this document, set this one field.
3. The command names the document, the field, and the new value. All other fields stay as they are.
4. The old program still does not know the phone. But now it cannot delete it.
5. So change only the field that belongs to you.

### 9. Two taps at the same moment

**Picture:** Two small programs, A and B, and the document in the middle. Left half, “write all”: both read {en, normal, phone} at the same moment. A writes large, B writes its own copy: fr, normal. The “large” of A gets red and is gone; the phone stays. Right half, “one field each”: A sets text, B sets lang, both stay, green. The two real outputs stand below: {"lang": "fr", "text": "normal", ...} and {"lang": "fr", "text": "large", ...}.

1. This has one more advantage. Two programs can change the same customer at the same moment.
2. One changes the letters, and the other one the language. Both read the full document first.
3. The first one writes large letters. The second one still has the document from before.
4. It writes French, and the old size of the letters. So the change of the first one is lost.
5. With one command for each field, the database does one after the other, and both changes stay.
6. This fault is called a lost update, and another lesson builds it up.

### 10. Keep what you do not know

**Picture:** An editor with two statements: ObjectNode s = (ObjectNode) json.readTree(stored); and s.put("text", "large"); The document as a small tree: a knot at the top, and three leaves: lang, text, phone. The leaf text changes, the leaf phone stays; a label “unknown, but kept”. Then the terminal: CopiesDemo keep, the table with 0.0% in each row. Last, the calendar: Thursday of the next week gets a green flag at the settings page, and the field phone on the profile page is covered until then.

1. Sometimes a program needs the full document, for example when it comes as a file or a message.
2. Then do not put it into a small class. Read it into a tree: all fields, with their names.
3. The program changes the one field that it knows, and it writes the tree back.
4. The phone is still in it, as a field that the program does not know, but keeps.
5. Olivia tests this as the old program, with ten thousand customers and five changes each.
6. At each step of the update, not one number is lost.
7. The next release of the settings page changes only its own field.
8. Until its last old copy is gone, the profile page hides the phone. So nobody can lose it.

### 11. A place of its own

**Picture:** The row of Edith again. Three more small programs appear around the document: “letters”, “mail”, “help desk”, each with a pen. Then a new empty column phone comes beside the document, and the number moves into it; a pen on the document cannot reach it. Then the shortcut: a moon, “in one night”. Two copies look at Edith: the old copy looks into the document and sees nothing, red; the new copy sees 01632 960142. The real line: old_copy (empty), new_copy 01632 960142.

1. Now comes a harder change. Olivia wants to give the phone a column of its own.
2. Then no program that writes the document can hurt it.
3. Her first idea: move all the numbers in one night, and start the new program.
4. She tries it in a test database, and she looks with both programs.
5. The new program finds the number in the column. The old one looks into the document: nothing.
6. And when an old copy saves a number, it goes into the document. The new one never sees it.
7. For eighteen minutes, people again miss their numbers. Does she need a night with the app closed?

### 12. The old bridge and the traffic

**Picture:** A river in a city, one old stone bridge, and a steady row of small cars in both directions. A worker with a plan. In a thought bubble, the bridge is gone, and two long rows of cars stand at both sides, red. The bubble goes away. Beside the old bridge, the first pillars of a new one come out of the water. The cars still drive over the old one.

1. Think of a city with one old bridge. It is too narrow. Each day, ten thousand cars need it.
2. The simple way: take the old one away, and build a wider one at the same place.
3. But then no car comes over the river for two years.
4. So the city builds the new bridge beside the old one. This costs more space, and more money.
5. But the old bridge stays open, and no car must wait.

### 13. Both are open

**Picture:** Both bridges are ready. On the new one, the first cars. At the fork, two drivers: one with an old map takes the old bridge, one with a new map takes the new one. Then a crack shows on the new bridge, a red sign, and all cars go over the old one again. The sign goes, and the cars come back. At the last sentence, the last car leaves the old bridge, and workers take it away, stone by stone.

1. Then the new bridge is ready, and both are open. Some drivers still have an old map.
2. They take the old bridge, and this is fine. They arrive too, and nobody must give them a new map.
3. And if the new bridge has a fault? Then a sign sends all cars over the old one again.
4. When no car comes over the old bridge any more, the city takes it away. This comes last.
5. At each moment, one way is open, and until the last step, the city can go back.
6. And no driver must change on a fixed day.

### 14. First more, then less

**Picture:** Left, small, the two bridges. Right, the row of Edith with two places: the document and the column. Lines join them: old bridge = the phone in the document, new bridge = the column phone, cars = the copies of the program. Then the place where the picture stops: one car, one bridge; but one change, two arrows, into both places; without the second arrow, the column gets grey: “old”. Below, the two words: expand, more; contract, less.

1. For Olivia, the old bridge is the phone in the document. The new bridge is a column for the phone.
2. The cars are the old and the new copies of the program.
3. One thing is different. A car uses one bridge, but a new number must go into both places.
4. If not, one of them has an old number.
5. So first she has more: two places. Later she has less: one place.
6. This way is called expand and contract. Olivia does it in five steps.

### 15. Step one: a new column

**Picture:** The console. Olivia types ALTER TABLE customers ADD COLUMN phone text; Above it the table before: three rows, 42, 43 and 44, with id and settings; 43 has no phone. After: the same rows, with a third column phone, empty. A small list of columns beside the table gets one new line; the rows do not move. Two bars: new column 1 ms, a time for each row 330 ms. Last, the old program writes into settings: green tick. And a small arrow back: DROP COLUMN.

1. Step one: she adds a column for the phone. The command is ALTER TABLE.
2. Before, each customer has a document. After that, each one also has an empty place for the phone.
3. In a test, this took one millisecond, with five hundred thousand customers. Why so quick?
4. The database only adds a name to its own list of columns. It does not write the rows.
5. Not each change is like this. If each row gets its own time, the database writes all rows.
6. What about the old copies? They never name the new column, so they still work.
7. And the way back? Delete the column. It is empty, so nothing is lost.

### 16. One millisecond, and nobody can read

**Picture:** A time line from 0 to 9 seconds with three rows. Report: a long bar from 0 to 8. ALTER: asks at 1, a grey waiting bar until 8, then a thin green line. Readers: small green dots, and from 1 on they pile up behind the ALTER, in red. Beside it three people at one door: the report is in the room, ALTER stands at the door with a sign “alone”, the readers stand behind it. Below, the real bars, one for each second: about 100, 100, 100, 9, 0, 0, 0, 0, 0, 0, then 800.

1. So she sends it to the real database. For seven seconds, no customer page opens. What happened?
2. You know a lock: who has it may work, and others wait. Readers share one, so all go in.
3. But ALTER changes the form of the table. So it needs the table alone.
4. At this moment, a report read the same table. It took eight seconds, and kept its lock to the end.
5. ALTER came one second after its start. So it waited for seven seconds.
6. Then came the readers. They fit together with the report. Why did they wait?
7. The database has a line. ALTER asked first, so new readers stand behind it.

### 17. A limit for the wait

**Picture:** The terminal: SET lock_timeout = '2s'; then the ALTER, then after two seconds the real answer: ERROR: canceling statement due to lock timeout. The time line again: the grey bar of ALTER ends at 3, the readers behind it go in, green; their wait: 1 to 2 seconds. At 9, ALTER comes again: 3 ms, green. A small loop beside it: “try, wait a bit, try again”.

1. Olivia can say how long ALTER may wait in the line. She sets a limit of two seconds.
2. Now ALTER waits for two seconds, and then it gives up with an error. Nothing is changed.
3. The line is free, and the readers go in. They waited for two seconds at most, and not for seven.
4. After the report, she tries again. ALTER gets the table, and it is ready in some milliseconds.
5. So: a short limit, a pause, and another try. Do this with each ALTER on a busy table.

### 18. Step two: write both places

**Picture:** An editor with one SQL statement of the new program: UPDATE customers SET settings = jsonb_set(settings, '{phone}', '"01632 960777"'), phone = '01632 960777' WHERE id = 43; Two arrows from the one statement to the two places. The table: customer 43 has the number in both places, green. Customers 42 and 44 have it only in the document; their column is empty. Above, the six copies change one after the other; the old ones write only the left place, the new ones both, and all read the left one.

1. Step two is a release. The new program writes each number into both places, with one command.
2. It still reads the old place, so a customer sees no difference.
3. Here, customer forty-three saves a number. It is in the document, and in the column.
4. In the update, old copies still write only the document. This is fine, because all copies read it.
5. The way back: take the old program again. The document has each number.
6. But look at Edith. She saves nothing, so her new place is still empty.

### 19. Step three: fill the old rows

**Picture:** Two ways, one below the other. Above: one big statement goes over a long row of 10 million small blocks from the left to the right; each block that it passed gets a small closed lock, and all locks open together at the end: 21 s. Edith taps on block 42 at second 2, and her wheel turns for 19 s, red. Below: the 500,000 customers as 100 blocks. One block lights up for a short moment, then a pause, then the next; Edith taps, and it works at once, green. A clock: 100 x 0.1 s = 10 s, and 2 s of work.

1. Step three: she fills the column with the numbers of the old rows.
2. She can do this with one command for all customers. Then each changed row is locked until the end.
3. In a test with ten million customers, this took twenty-one seconds.
4. Edith saved her letters in this time, and her page waited for nineteen seconds.
5. So Olivia fills in parts: five thousand customers, a short pause, and the next five thousand.
6. Five hundred thousand customers are one hundred parts, and each pause is a tenth of a second.
7. That is ten seconds of pauses, and two of work. The slowest save took about thirty milliseconds.
8. The way back? Nobody reads the column yet, so she can stop at any time.

### 20. Count before you go on

**Picture:** The console: SELECT count(*) AS different FROM customers WHERE phone IS DISTINCT FROM settings->>'phone'; the answer: 0, green. Then a small replay, “too early”: customer 44 gets filled, 960144 in both places; then an old grey copy writes 960666 into the document only. The two counters: empty places 0, green; different places 1, red. Then the order as two cards: first all copies new, then fill.

1. Is the column now complete? The database can count: in how many rows are the two places different?
2. The answer must be zero.
3. Why not count the empty places? Say she fills too early, and one old copy still runs.
4. Then customer forty-four gets a new number there. The old copy writes only the document.
5. The column is not empty. But it has the old number.
6. So she fills only when each copy writes both places. Then she counts the different ones.

### 21. Step four: read the new place

**Picture:** The six copies read the left place, the document. A new release “reads the column” goes over them, 18 minutes; then an error shows up on the page: the number without its first zero, 1632 960142, red; and again 18 minutes back. Then another picture: inside each copy lie both ways, “old place” and “new place”, and a small lever between them. In the database a table switches with one row: phone_from_column, f. Each copy looks at it every 5 seconds. The row gets t, and the levers go over one after the other.

1. Step four: the program reads the column. This is the moment when people can see a fault.
2. With a release, the way back is another release: eighteen minutes of wrong pages.
3. So Olivia puts both ways into the program: read the old place, or read the new one.
4. Which one? This stands outside the program, in one row of a small table: on or off.
5. Each copy looks at this row every five seconds.
6. The release comes first, with the switch off, so nothing changes. Later, she sets it to on.
7. Such a switch is called a feature flag.

### 22. Off after five seconds

**Picture:** The terminal with the real output of SwitchDemo: copy 3: on after 0.4 s ... copy 2: on after 2.9 s, then off after 1.5 s ... 4.0 s. Above it the six copies with their levers. Two bars on one true scale: another release 18 minutes, the switch 5 seconds, so small that you nearly do not see it. Then both places side by side with the same number: “off is safe, because both are written”.

1. Olivia tests it with six copies. She sets the switch to on.
2. After three seconds, all six read the column. Then she sets it to off.
3. After four seconds, all six read the document again. It never takes more than about five.
4. And no number is lost, because the program still writes both places.
5. So for some days, she watches the pages, and she can go back at any time.
6. Such a switch also hid the phone on the profile page.

### 23. An old switch with a new meaning

**Picture:** A calm time line: 2003, 2005, 2012. Eight server cards in a row. Each has a switch with the same name. 2003: “old program, no longer used”, but the code stays in a grey box. 2012: seven cards get new code behind the switch, blue; card 8 keeps the grey box. The switch goes on: seven do the right thing, and number 8 sends one order after the other, in red. A clock: 45 minutes. A card: 460 million dollars. Below: “Source: order of the SEC, 2013”.

1. A switch also has a price. When nobody needs it any more, somebody must take it out.
2. In 2012, the trading company Knight Capital used an old switch again, for a new program.
3. In the past, this switch had started another program. Its code was old, but still there.
4. The new program went to seven of eight servers. Somebody forgot the last one.
5. On this server, the switch started the old code. It sent millions of orders in forty-five minutes.
6. The company lost more than four hundred sixty million dollars.
7. So give a new meaning a new name, and take old switches and their code away.

### 24. Step five: take the old place away

**Picture:** The table with the three customers. First a release: the arrow into the document gets grey, only the arrow into the column stays. Customer 43 gets a new number: the column has 960888, the document still 960777, in red, with the label “from here, no quick way back”. Then the parts run again, and the field phone goes out of each document: {"lang": "en", "text": "large"}, and the column keeps 01632 960142. Count: 0 old places.

1. Step five begins when all copies read the column for some days, and no fault came.
2. Now a release stops the write into the document. Here, the quick way back ends.
3. Why? Customer forty-three gets a new number. The column has it, and the document has the old one.
4. If she sets the switch to off now, people see the old number.
5. So Olivia looks first: does any program still read the phone in the document?
6. When the answer is no, she takes it out, again in parts of five thousand.
7. The number of Edith is in one place again, and this time, it is the column.

### 25. Five steps, and the way back

**Picture:** One map with the two bridges on top and a table with five rows, each row lights up at its word: 1 add the column; way back: delete it. 2 write both; way back: the old program. 3 fill, and count; way back: nobody reads it yet. 4 read the new place, with a switch; way back: off, 5 seconds. 5 write only the new one, then take the old one away; way back: no quick one. Beside each row the two places of Edith: full or empty.

1. All steps in one picture. One: add the new place, with a limit for the wait.
2. Two: write both places. Three: fill the old rows, in parts, and count the different ones.
3. Four: read the new place, behind a switch.
4. Five: write only the new place, and take the old one away.
5. Before the next step, all copies must be ready. So old and new always fit together.
6. Until step four, the way back is quick. After that, it is as long as the way there.

### 26. When a short stop is fine

**Picture:** Two cards. Left: a small tool with five people, a door sign “closed from 18:00 to 18:10”, and one arrow from old to new. Right: the app with 500,000 customers, day and night, and the five steps. Then a third, small card: a new field, grey, with a note “show it after the last old copy is gone”.

1. Do you always need five steps? No. They cost three releases, and many days.
2. Say a tool has five users in your office. Then tell them: closed for ten minutes.
3. Stop the program, change the table, and start the new one.
4. No old copy runs, so nothing can go wrong between old and new.
5. And for a new field, a switch is often enough: show it only when no old program runs.

### 27. Dos and don’ts

**Picture:** Two cards: Do and Do not, with three rows each.

1. Do change only your own field, because you do not know all the others.
2. Do test with an old and a new copy side by side, because each release has both.
3. Do set a limit for the wait before each ALTER, because all readers stand behind it.
4. Do not take a thing away in the release that stops its use, because old copies still need it.
5. Do not fill a large table with one command, because people wait for its locks.
6. Do not give an old name a new meaning, because an old program still uses the old one.

### 28. Edith, some weeks later

**Picture:** Edith in her armchair again. The calendar: some weeks later. She makes the letters larger. The page of her daughter: 01632 960142, in green. Behind her the letter of step 1: one word is changed, and the line with the number is there. Then her row: the document {"lang": "en", "text": "large"} and the column phone: 01632 960142. Your turn: an editor with the three words load, change, save, and a magnifying glass on them.

1. When the last old copy was gone, Edith saved the number one more time.
2. Since then, she made the letters larger, and the number moved to a new place.
3. Some weeks later, she opens the page. The number of her daughter is there.
4. Now it is your turn. Search your code for a place that loads a full record.
5. Does it change one field, and save all of them? Then let it write only this one field.
