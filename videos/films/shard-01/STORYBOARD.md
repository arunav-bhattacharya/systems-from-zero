# Split data by the question: storyboard

**Claim:** When you split data by time, all new rows go to one server. So choose the shard key from the questions of the app, and look at the work of each server.

**The idea:** Alice splits the payments of a year over four servers, three months for each. The disks are equal, but each new payment has the date of today, so one server gets all the work. Parents before four desks at a school show one time, in steps 6 and 7, the two ways to split and the price of each. Then the same twelve payment cards go through three ways: by date, by the hash of the payment number, and by shop. Alice writes down the ten questions of the app, and nine of them name a shop. One very large shop needs a list, and later a server of its own. In the end, the graph of the opening is equal.

| Real thing | In the story |
|---|---|
| A payment | A family |
| A server | A desk |
| The shard key | The first letter, or the last two digits of the telephone number |
| A range question | All families from A to C |

## Where the comparison stops

1. The day at the school ends. New payments come for ever, and with a range by date, they always come at the same end.
2. In step 26, one server with four processors saved 27,746 payments in a second. There, a payment is one new row on a quick disk. At Fernpay, each payment changes ten rows, for example the balance of the shop and the list of its invoices.
3. Fernpay, its twenty terabytes, the twenty thousand payments in a second, the ten rows for each payment, the eight thousand of one server and the disk of twenty terabytes are an example. Each of the four servers has such a disk too. So in step 23, it has space for the old and the new tables. In the test, 2,000,000 payments with their indexes need about 180 bytes each. So twenty terabytes are about one hundred billion payments.
4. Would a real team do this? Yes: a table for each month is a normal advice for large tables, and the step to three months on each server is small. The same mistake comes with each value that grows: a payment number in ranges, or an identifier that begins with the time.
5. Fernpay keeps one year. On the first of October, server four had October to December of the year before. Four days of new payments are about one hundredth of a year, so the disks still look equal.
6. All tests ran with PostgreSQL 18.7 in Docker on one Mac, with 0.7 of a processor for each server, 1,000 shops and 2,000,000 payments. The network between them costs nearly nothing. The proportion is the one of the story: 15,000 payments come in, and one server saves about 6,000.
7. The sizes of the shops follow a curve: the largest has 13.4 of 100 payments, the next one half of it, then one third. Real shops have other sizes, but some are always much larger than the others.
8. The hash of this film is the first two bytes of MD5, a number from 0 to 65,535, because it is short enough for the head. Real systems take more bytes.
9. The servers have the numbers 1 to 4. So the program adds one to what is left after the division.
10. With a fifth server and a division by five, 7,947 of 10,000 payments get another server. The video about moving data shows better ways. With the list, only the shops move that you choose.
11. On the test data, four servers together are sometimes quicker than one, because each has less to read. The price is the work of four servers for one question, and the wait for the slowest one.
12. The old database had a table for each month. Such a database checks the invoice only inside one month. Two taps nearly always come in the same month, so the rule worked for them.
13. In step 16, the two payments have different numbers, because the app gives each tap a new one. A better app sends the same number again, but then, a program must still check it.
14. In step 23, the test moved all payments while nobody paid. Payments that change during the move are the hard part, and they were not tested.
15. The list must be equal in all programs, and the database with the list needs a copy and a backup. In a program with an old list, the invoice check looks at the wrong server too. How a change of it comes to all of them is a part of the video about moving data.
16. The sale in step 22 is a test: 18,000 payments come in each second, and 5,000 of them are from shop 42. Without the sale, it makes 2,000 in this test. At Fernpay, 13.4 percent of 20,000 are about 2,700. In the test, server five was empty at the start, and no old payments were moved.
17. All names, amounts, numbers and the company are invented.

## Steps

| Step | Title | View | About |
|---|---|---|---|
| 1 | One server has all the work |  | 29 s |
| 2 | Equal disks, unequal work |  | 31 s |
| 3 | Why split at all? |  | 29 s |
| 4 | Does a copy help? |  | 29 s |
| 5 | Cut the rows |  | 32 s |
| 6 | Four desks |  | 36 s |
| 7 | All families from A to C |  | 33 s |
| 8 | Who knows the server? |  | 34 s |
| 9 | Why the date? |  | 32 s |
| 10 | Twelve cards |  | 34 s |
| 11 | Why the test was green |  | 32 s |
| 12 | A number from a text |  | 27 s |
| 13 | Divide by four, and look at what is left |  | 34 s |
| 14 | The same twelve cards |  | 31 s |
| 15 | One question, four servers |  | 34 s |
| 16 | Paid two times |  | 31 s |
| 17 | The ten questions of the app |  | 30 s |
| 18 | By shop |  | 29 s |
| 19 | What is hard after each split |  | 34 s |
| 20 | One very large shop |  | 27 s |
| 21 | A list of the shops |  | 44 s |
| 22 | A server of its own |  | 36 s |
| 23 | The old payments must move |  | 40 s |
| 24 | Three ways and ten questions |  | 25 s |
| 25 | All parts in one picture |  | 25 s |
| 26 | When you do not split |  | 42 s |
| 27 | Dos and don’ts |  | 37 s |
| 28 | The same graph, now equal |  | 29 s |

Total: about 15:03.

### 1. One server has all the work

**Picture:** Alice at her desk, worried, the laptop open, a calculator and white paper beside it. Her screen: four small graphs, “new payments”: server 1: 0, server 2: 0, server 3: 0, and server 4: 100, red. Behind the scene: four equal water tanks in a straight row under one pipe; three are quiet and half full, and the last one runs over, red. Expected: “25, 25, 25, 25”. Wrong: “0, 0, 0, 100”. At the title, the pipe gets four equal arms, one over each tank, and all four rise together, green.

1. One database server was too small for all payments of a company.
2. So Alice split them over four servers. Each server has three months of the year.
3. The disks are equal, and the first tests were green.
4. But since the first of October, one server gets all new payments.
5. The three others do nothing, and the customers wait as long as before.
6. In this video, you split data over servers, and you choose the value that decides.

### 2. Equal disks, unequal work

**Picture:** The name card of Alice, “Fernpay, card payments for shops”. A card machine; a payment becomes one row in a small table: 6001, shop 12, 50 dollars, 5 October. Then four equal computers with the PostgreSQL logo, 1 to 4. The screen of Alice, first graph, “disks, in terabytes”: 5, 5, 5, 5, green. A second graph comes beside it, “of 100 new payments”: 0, 0, 0, 100, the last bar red; server 4 gets hot, and the servers 1 to 3 get small moons. At the last sentence, a calendar page falls on the second graph and hides it: “nobody looked”.

1. Alice works at Fernpay, a company that takes card payments for shops.
2. Each payment is one row in a table. A database server is a computer that keeps such tables.
3. Alice has four of them. She opens the graph of the disks: five terabytes on each. Perfect.
4. Then she opens the graph of the new payments.
5. Of one hundred new payments, one hundred go to server four.
6. For four days, nobody looked at this graph, because the full disk was the problem before.

### 3. Why split at all?

**Picture:** A calendar page: “September”. One single server. First a disk as a glass of 20 TB: the payments of a year fill it up to the edge, “20 of 20 TB”, and the next one does not fit, red. Then a clock: 12:00, and a gate at the server: 20,000 small green payments come in each second, each one changes ten small rows, 8,000 go through, and a queue grows in front of the gate, red. Two cards stay: “20 of 20 TB: full”, “20,000, and 8,000 go through”.

1. Why did she split at all? In September, Fernpay had one server, and it had two limits.
2. The first one is the disk. The payments of one year need twenty terabytes, and now it is full.
3. The other one is the work. At noon, twenty thousand payments come in each second.
4. Each payment changes ten rows. So this server saves eight thousand in a second, and not more.
5. So the others wait, and the queue gets longer and longer.

### 4. Does a copy help?

**Picture:** The server of step 3, and a second one beside it with the sign “copy”. All rows come over: 20 of 20 TB beside 20 of 20 TB, two full glasses, red. Then the gate: a payment goes into the server, and the same payment goes on to the copy; both counters run with the same numbers: 20,000 and 20,000. The real lines of the test, two consoles “server 1” and “copy of server 1”: new_payments, 45368 and 45368. Last, blue question cards go to the copy, a green tick; green payment cards, a red cross.

1. Does a copy help? A copy is another server with the same rows.
2. The same rows need the same space, so the disk of a copy is full too.
3. And a copy follows each change, so it must save all new payments too.
4. In a test, Alice counts on both sides. The copy saved the same number as the first server.
5. So copies help when many people ask questions. They do not help with too many new rows.

### 5. Cut the rows

**Picture:** The table of payments as a long sheet, and a pair of scissors cuts between the rows, never through a row. The four pieces go to four servers; one single row lights up: it is on server 3, and on no other. Then the sums: 20 TB : 4 = 5 TB; 20,000 : 4 = 5,000, each with a green tick, and a small yellow card “if it is equal”. The name “shard” at a piece. Last, one payment row with five values: payment, shop, invoice, amount, date; a magnifying glass goes from one value to the next, with a question mark and the name “shard key”.

1. So Alice must cut the rows. Each payment goes to one server, and only to this one.
2. Twenty terabytes on four servers are five for each. Now each disk has much space.
3. Twenty thousand payments on four servers are five thousand for each. One server can save them.
4. But this is true only if each server really gets the same.
5. The rows of one server are called a shard.
6. Which row goes where? One value of the row decides it. This value is called the shard key.

### 6. Four desks

**Picture:** A school hall, soft 3D. Four desks with a teacher behind each one, and many parents. Signs on the desks: “A to F”, “G to L”, “M to R”, “S to Z”. At the word, many parents with an S on their paper go to desk four, a long queue, red; at desk two, the teacher yawns. Then the signs turn around: “00 to 24”, “25 to 49”, “50 to 74”, “75 to 99”; each parent holds a telephone with the last two digits lit up; the parents go to four equal queues, green.

1. Think of the first day at a school. Hundreds of parents stand in the hall, before four desks.
2. Who goes to which desk? One idea is the first letter of the family name.
3. But this year, many names begin with S. So desk four has a long queue, and desk two has none.
4. Another idea is the telephone number. Only the last two digits count.
5. Zero to twenty-four goes to desk one, twenty-five to forty-nine to desk two, and so on.
6. These digits say nothing about the family, so they are mixed well. Now all four queues are equal.

### 7. All families from A to C

**Picture:** The same hall. A speech bubble of the head teacher: “All families from A to C, please”. First with the letters: desk one lights up, three parents step out, green. Then the signs turn to the digits: the same three parents stand at three different desks, and the head teacher walks to all four; a counter: 4 desks. Then the lines between the two worlds: family = payment, desk = server, letter or digits = shard key. At the last sentence, the clock in the hall stops at 10:00, the hall is empty; beside it, small payments run on and on.

1. Then the head teacher needs all families from A to C.
2. With the letters, this is easy. All of them stand at desk one.
3. With the telephone numbers, they can stand at any desk. So somebody must ask all four.
4. One way makes the queues equal. The other one makes this question easy.
5. A family is a payment, a desk is a server, and the letter or the digits are the shard key.
6. One thing is different. This day at school ends, but new payments come for ever.

### 8. Who knows the server?

**Picture:** Back at Fernpay. A payment with a question mark stands before four servers. The servers have closed eyes: “I know only my own rows”. In front of them the program, a card with code, as in an editor: int serverFor(LocalDate day) { return (day.getMonthValue() - 1) / 3 + 1; }. Below it a calculation that runs two times, each part at its word: “3 March: month 3: 3 - 1 = 2; 2 / 3 = 0; 0 + 1 = server 1”, and “5 October: month 10: 10 - 1 = 9; 9 / 3 = 3; 3 + 1 = server 4”. The two payments go their ways. A small card: “a whole number: 2 / 3 is 0”.

1. Back to Fernpay. A payment comes in. Who knows its server?
2. Not the servers. Each one is a normal database, and it does not know the three others.
3. The program knows it. It has one small function: a date goes in, and a server comes out.
4. March is month three. Minus one is two. Divided by three is zero: only whole numbers count.
5. Plus one: server one.
6. October is month ten. Minus one is nine, divided by three is three, plus one: server four.
7. So each server gets three months.

### 9. Why the date?

**Picture:** Twelve small tables in one old server, each with the name of a month; they go over in groups of three to the servers 1 to 4. Then the console “the program”: a question, “all payments of 3 March”; only server 1 lights up, and four payments with this date come out: 2001, 2002, 2003, 2004, green. The name “range” as a bracket from “3 March, 00:00” to “3 March, 24:00”. Last, one old month table gets grey and goes into a paper basket at once: the real line DROP TABLE, Time: 1.824 ms; beside it DELETE 169864, Time: 54.839 ms.

1. This was not a stupid idea. In the old database, each month had its own table.
2. So Alice only had to move tables: three of them to each server.
3. And some questions get easy. All payments of the third of March? The program asks only server one.
4. Such a question is a range: all values from here to there. Neighbours in time live together.
5. Old months go away quickly too: one command throws a full table away.
6. This way to split is called a split by range.

### 10. Twelve cards

**Picture:** The desk of Alice with white paper cards, and four boxes of paper with the numbers 1 to 4. Twelve cards, each one with three lines: “6001, shop 12, 5 October”, “6002, shop 42, 5 October” and so on to 6012. The first card goes through the small function of step 8: “month 10, server 4”, and falls into box 4. Then the next one, and then all the others quickly: box 4 is too high, red; the boxes 1 to 3 hold only the four grey cards of 3 March in box 1. Last, a calendar turns to January: the same pile grows in box 1.

1. Now Alice takes twelve payments of today, and writes them on paper cards.
2. Each card has the payment number, the shop, and the date. She asks the function for each one.
3. Month ten, server four. Month ten, server four. All twelve go to the same server.
4. This is no accident. People pay today, so each new payment has the newest date.
5. A value that grows with the time sends all new rows to one place.
6. In January, this place is server one. The fault moves, but it does not go away.

### 11. Why the test was green

**Picture:** The console “test on a laptop”, four small servers. A switch with two positions: “days: year” and “days: today”. First “year”: many small payments with dates of all months fly to all four; the real lines: of 100 new: 24.6, 25.2, 25.0, 25.2, and 17 still wait, green. Then the hand turns the switch to “today”: all payments go to server 4; the real lines: 0.0, 0.0, 0.0, 100.0; saved 6,465 in a second; 85,343 still wait after 10 s, red. Above it, always the same: 15,000 come in each second.

1. But Alice made a test before. Why did it not show this?
2. She loaded the payments of a full year, all months at one time.
3. She runs it again on a laptop, with four small servers and fifteen thousand payments in a second.
4. With days from the full year, each server gets one quarter of them, and nobody waits.
5. Then she changes one thing: all payments are from today.
6. Server four saves about six thousand in a second. After ten seconds, over eighty thousand wait.

### 12. A number from a text

**Picture:** A payment card 6001 goes into a small machine with the sign “hash”; out comes the number 59,928. Then 6002: 19,201. Then 6003: 31,435. On a line from 0 to 65,535 the three results stand far from each other; the three inputs stand side by side on a small line above. Then 6001 goes in again: 59,928, the same place, a green equals sign. In the corner a small label “the first two bytes of MD5”.

1. So the shard key must not grow with the time. Alice tries the payment number.
2. But this number grows too: 6001, 6002, 6003. So she mixes it first.
3. A hash function takes a text, here the digits 6001, and makes a number from it.
4. Here, 6001 gives 59,928. The next payment, 6002, gives 19,201.
5. But the same text gives the same number each time. So the program finds the payment again.

### 13. Divide by four, and look at what is left

**Picture:** The number 59,928. All digits but the last two get grey: 28. Below it seven rows of four points, and nothing is left: “left: 0”, plus 1 = server 1, and the card 6001 goes there. Then 19,201: only 01 stays; no full row of four, one point is left: “left: 1”, plus 1 = server 2, and the card 6002 goes there. Then the editor with the function of step 8: the old line gets grey, and the new one comes: int serverFor(long payment) { return hash(payment) % 4 + 1; }. The sign % gets a small label: “what is left after the division”.

1. Now this hash must become a server: one, two, three or four.
2. Divide it by four, and look at what is left. It is always zero, one, two or three.
3. Look only at the last two digits. This is enough, because one hundred is twenty-five times four.
4. The first hash ends with twenty-eight, seven times four. Zero is left. Plus one: server one.
5. The next hash ends with zero one. One is left. Plus one: server two.
6. In the program, one line changes. This way is called a split by hash.

### 14. The same twelve cards

**Picture:** The desk with the four boxes again; the pile of box 4 gets up, and each card flies to its new box: box 1: 6001, 6010, 6011, 6012; box 2: 6002, 6005; box 3: 6004, 6006, 6007; box 4: 6003, 6008, 6009. The counts 4, 2, 3, 3. Then four bars for 10,000 payments: 2,532, 2,452, 2,479, 2,537, green. Then the load test, “today”: 25, 25, 25, 25 of 100, and 18 still wait. Last, a small row “6004, 6008, 6012 ...”: with the number alone all fall into box 1, red; through the hash they spread, green.

1. The same twelve cards: four go to server one, then two, three, and three.
2. With so few cards, this is not quite equal. With ten thousand, each server gets about one quarter.
3. In the load test with payments of today, each server has work now, and no queue grows.
4. Why not divide the payment number itself? This works only when all numbers are used.
5. If all numbers come in steps of four, the same is left each time. So all go to one server.

### 15. One question, four servers

**Picture:** The four grey cards of 3 March leave box 1, and each one goes to another box: 2004 to box 1, 2003 to box 2, 2002 to box 3, 2001 to box 4. The question “all payments of 3 March” goes from the program to all four servers at the same time; three answers come back at once, the one of server 3 comes late; only then the program adds up. A stopwatch: one server: 0.7 ms; four servers: 211 ms, red. The label at server 3: “waits 200 ms, on purpose”.

1. And the four payments of the third of March? Now each one is on another server.
2. Nothing in a hash says March. So the program must ask all four servers.
3. It asks them at the same time, adds up the answers, and waits for the last one.
4. In a test, server three answers two hundred milliseconds late, on purpose.
5. By date, the program does not need this server, and the answer comes in one millisecond.
6. By hash, it needs all four. The answer takes more than two hundred: the slowest server decides.

### 16. Paid two times

**Picture:** A card machine in shop 42, and an invoice “1007, 50 dollars”. A finger taps two times; two payments come: 6013 and 6014, both with the invoice 1007. Through the hash: 6013 goes to server 4, 6014 to server 1. Two consoles, “server 4, a test” and “server 1, a test”: INSERT 0 1, and INSERT 0 1. In each server the rule “one shop, one invoice” looks around: only its own rows, no other one. A bank card with “- 50” and “- 50”, red.

1. A split by hash also breaks a rule.
2. At Fernpay, each invoice of a shop can be paid only one time. The database checks this.
3. Now a customer taps two times. Two payments come in, with two numbers, for the same invoice.
4. The hash sends one of them to server four, and the other one to server one.
5. Each server looks at its own rows, finds no such invoice, and says: saved.
6. The customer pays two times, and no server shows an error.

### 17. The ten questions of the app

**Picture:** A sheet of paper, and Alice writes. Ten short lines come, one after the other, and in nine of them the word “shop” gets blue: save a payment of a shop; its payments of one day; its sum of March; one of its payments; give money back; was this invoice paid?; its 20 largest payments; its full year; the money that it gave back; and the last one: all shops, 3 March, for the bank. A counter: 9 and 1. Beside the last line a moon: “one time each night”.

1. The date was wrong, and the payment number was wrong too. What is right?
2. Alice writes down what the app asks. How much did this shop earn in March?
3. Was this invoice of the shop paid already? Which were its largest payments?
4. It also saves payments, and gives money back.
5. She finds ten questions. Nine of them name one shop.
6. Only the last one does not. The bank needs all payments of one day, one time each night.

### 18. By shop

**Picture:** The function of step 13 in the editor; one line changes: int serverFor(int shop) { return hash(shop) % 4 + 1; }. “shop 42”: 41,424, ends with 24, left: 0, server 1. The twelve cards fly again: box 1: the three cards of shop 42; box 2: shop 23, shop 61; box 3: shop 12, 12 and 300; box 4: shop 15, 15, 55, 90. The counts 3, 2, 3, 4. Then a question “the sum of March, shop 42”: one server. Then the payments 6013 and 6014 again, both to server 1: INSERT 0 1, green, and ERROR: duplicate key value violates unique constraint; the finger taps two times, and the bank card shows only one “- 50”.

1. So the shop becomes the shard key. Again, only one line of the program changes.
2. The hash of shop 42 ends with twenty-four. Divided by four, zero is left. Plus one: server one.
3. The twelve cards go to the four servers again: three, two, three, and four.
4. All nine questions about a shop need only one server now.
5. And the two taps of the customer? Both come to one server now, and it refuses the later one.

### 19. What is hard after each split

**Picture:** Three small scenes side by side. First: the question of the bank goes to all four, four sums come back: four small sheets with a sum sign, and the program adds up. Then: shop 12 on server 3 and shop 42 on server 1 with an arrow “money”; server 1 says saved, server 3 goes dark: half a change, red; a card “two-phase commit”. Then: each server gives its 20 largest payments, 80 come together, and 20 stay.

1. The tenth question still needs all four servers. At night, one time, this is fine.
2. But each split makes some things hard, because they need rows from two servers.
3. Shop 12 sends money to shop 42. This changes a row on server three, and a row on server one.
4. If one server stops in the middle, only half is done. So both need a way to agree.
5. And the twenty largest payments of all shops? Each server gives its own twenty.
6. Then the program chooses the best twenty of these eighty.

### 20. One very large shop

**Picture:** The console “test on a laptop”, split by shop: of 100 new: 30.5, 19.8, 23.3, 26.4. The bar of server 1 is higher, yellow. Then the inside of server 1: 239 small house fronts, all equal in size; then they get their true size: one of them, shop 42, gets very large: 13.4, and the others stay small. A scale: “239, 255, 254, 252 shops”, nearly level; below it a second scale with the payments, not level.

1. Then Alice looks at the work again. By shop, server one gets thirty of one hundred new payments.
2. Server two gets only twenty. Why?
3. The hash gives each server about two hundred and fifty shops. But shops are not equal.
4. In this test, the largest one is shop 42. It alone makes thirteen of one hundred payments.
5. So a hash makes the number of the shops equal, and not their work.

### 21. A list of the shops

**Picture:** A sheet with two columns, “shop” and “server”. The shops stand in a row, the largest first: 42, 2, 3, 4, 5. Above the four servers, four bars. At each word a shop goes to the lowest bar: 42 to server 1, 2 to server 2, 3 to server 3, 4 to server 4, 5 to server 4 too; the sheet gets an entry for each one. Then the small ones come quickly, and all bars reach the same height: 25.0, 25.0, 25.0, 25.0; below them 243, 252, 253, 252 shops. The sheet lies in one small database, and two programs each get a copy of it; one old copy says “42, server 3”, and a payment goes to the wrong server, red; then its copy is equal again, green. Each program has the sheet beside it now, and the line: return list.get(shop);. At the last sentence, a fifth server comes, grey: on the left, with the hash, 7,947 of 10,000 small payments fly to another server, red; on the right, with the list, one shop moves over, green.

1. So Alice does not let the hash decide. She makes a list: which shop lives on which server?
2. She begins with the largest shop. Shop 42 goes to server one.
3. The next three go to the servers two, three and four.
4. From then on, each shop goes to the server with the least work.
5. In the end, each server has one quarter of the payments.
6. The list is a small table in one database. Each program keeps a copy of it in its memory.
7. All copies must be equal. With an old list, a payment goes to the wrong server.
8. With a hash, a fifth server moves eight of ten payments. With the list, only the shops you choose.

### 22. A server of its own

**Picture:** A poster in the window of shop 42: “Sale, 27 November”. The console “test on a laptop”: its bar grows from 2,000 to 5,000 payments in a second. In the test, server 1 gets red; the small shops beside shop 42 wait: 662, 650 and 583 ms in three tests. Then a fifth server comes, still empty; the old payments of shop 42 go over, and a green tick says that both sides are equal; only then, in the list, the entry “42, server 1” turns into “42, server 5”; the small shops: 2.1 ms, green; server 5: 83 percent busy, green. Last, a shop that is larger than a server, and a pair of scissors: “another video”.

1. In November, shop 42 plans a sale: more than two times its normal payments.
2. In a test of this sale, server one is at its limit. Its small shops wait over half a second.
3. So the large shop needs a server of its own.
4. First, all old payments of the shop go there too. Then one entry changes: shop 42, server five.
5. Now a payment of the small shops takes two milliseconds again, and the sale runs too.
6. And a shop that is too large for a full server? It must be cut itself. This is another video.

### 23. The old payments must move

**Picture:** The real servers, still by date. Two moments on a time line. First “tonight”: a new payment comes; the program looks with a magnifying glass for its invoice at the old place, server 1 to 4 by date: not there, green; only then it goes through the list to the server of its shop. Then many go this way, and the queue at server 4 goes away. Then a small worker takes the old payments of one shop after the other, and brings them to the server of the shop. A question about shop 15 goes to both places, old and new. Then the console “test”: by_date 2000000 payments, 100968838 dollars; by_list 2000000 payments, 100968838 dollars; all 1000 shops are equal, green. Only then the old tables get grey. On each real server, a glass shows the old and the new tables side by side, “5 TB and 5 TB, of 20”.

1. But the real payments still lie by date. Who brings them to their new places?
2. First, the program checks each invoice at the old place. Then it saves at the server of the shop.
3. Now the queue at server four ends at once.
4. Then a program moves the old payments, shop after shop, in the quiet hours.
5. Until a shop is ready, each question and each invoice check must look at the old place too.
6. In a test, Alice counts before and after: two million payments, and the same sum for each shop.
7. Only then, she deletes the old tables. A full move has more traps, and another video shows them.

### 24. Three ways and ten questions

**Picture:** One table with three rows and three columns. Head: “shard key”, “new payments”, “questions for one server”. Row “date”: all to one, red; 4 of 10. Row “hash of the payment number”: equal, green; 3 of 10, red. Row “shop, with the list”: equal, green; 9 of 10, green. Each cell comes at its word. Last, the sheet with the ten questions slides beside the table, and its blue word “shop” points at the last row.

1. By date, four of the ten questions need one server. But all new payments go to the same one.
2. By the hash of the payment number, the work is equal. But only three questions need one server.
3. By shop, nine questions need one server, and with the list, the work is equal too.
4. For another app, another way can be better. Your questions decide, and not the servers.

### 25. All parts in one picture

**Picture:** One map: on the left a card machine of shop 42; in the middle the program with the list; on the right the servers 1 to 4 in a column, server 5 below them with a dashed line, and a small copy behind each server. Each way lights up at its word: payment to the program; a look into the list: 42, server 1; the payment to server 1; its rule “one shop, one invoice”; the question of the bank to all four, and four answers back; the copies behind the servers.

1. A payment of shop 42 comes to the program.
2. The program looks into its list, and finds server one.
3. Only server one saves the payment, and it checks the invoice.
4. The question of the bank goes to all servers, and the program adds up the answers.
5. And each server still needs a copy, because a computer can break. The split does not replace it.

### 26. When you do not split

**Picture:** A stair with four steps, each one lights up at its word: 1 “a larger server”: the console “test on a laptop, one server”: 4 processors, 27,746 payments in a second, with a small label “one row for each payment”; 2 “a table for each month, in one database”, with the invoice 1007 in September and again in October, yellow; 3 “old months in files”: two blocks, “in the table: 29 MB” and “in a packed file: 2.2 MB”; 4 “split”, small and far up. At the first sentence a small counter of a normal shop app: “20 in a second”.

1. Most apps never need a split. In a test, one larger server saved 27,000 simple rows in a second.
2. At Fernpay, each payment changes ten rows, so there, one server was too small.
3. So first, take a larger server. It is one computer, and all questions stay easy.
4. Then give each month its own table, in the same database. Old months go away with one command.
5. But then, the database checks an invoice only inside one month. So the program must check more.
6. Or put old months into files. In the test, a file needs less than one tenth of the space.
7. Split only when the largest server that you can get is too small.

### 27. Dos and don’ts

**Picture:** Two cards: Do with three rows, and Do not with three rows.

1. Do write down your questions first, because the shard key must be in most of them.
2. Do test with the payments of today, because a full year hides a busy server.
3. Do look at the work of each server, and not only at the disks, because equal disks can hide it.
4. Do not split by a value that grows with the time, because all new rows go to one server.
5. Do not choose a hash only because it is equal, because most questions can need all servers.
6. Do not split early, because each split makes your rules and your questions harder.

### 28. The same graph, now equal

**Picture:** The desk of step 1, Alice calm now. Her screen shows the same four small graphs, “new payments”: 25, 25, 25, 25, green. A clock: 12:00, and no queue. Behind the scene again: the pipe with four arms, and four tanks that rise together. Your turn: a white sheet with ten empty lines, and a question mark at the first column.

1. Some weeks later, Alice opens the same graph. Each server gets twenty-five of one hundred.
2. It is noon, and nobody waits.
3. Now it is your turn. Take your busiest table, and write down the ten questions of your app.
4. Which value do most of them name? This is your best idea for a shard key.
5. Then ask one more thing: where do all rows of today go?
6. If they all go to one place, take another value.
