#!/usr/bin/env python3
"""The script of the film of shard-01, "One server has all the work". Run: python3 brief/gen/shard01_film.py
It writes videos/films/shard-01/story.json and commands.txt. Each output that the film shows is in brief/runs/shard-01: cards.log (the twelve cards, the hash, the
invoice that is paid two times), load.log (new payments on the four servers), ask.log (the ten questions), move.log (the list of the shops, and the move) and one.log
(a copy, one larger server, a table for each month)."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
S = []
def step(title, picture, *lines, **k): S.append({"title": title, "picture": picture, **k, "lines": list(lines)})

step("One server has all the work",
     "Alice at her desk, worried, the laptop open, a calculator and white paper beside it. Her screen: four small graphs, “new payments”: server 1: 0, server 2: 0, server 3: 0, and server 4: 100, red. Behind the scene: four equal water tanks in a straight row under one pipe; three are quiet and half full, and the last one runs over, red. Expected: “25, 25, 25, 25”. Wrong: “0, 0, 0, 100”. At the title, the pipe gets four equal arms, one over each tank, and all four rise together, green.",
     "One database server was too small for all payments of a company.",
     "So Alice split them over four servers. Each server has three months of the year.",
     "The disks are equal, and the first tests were green.",
     "But since the first of October, one server gets all new payments.",
     "The three others do nothing, and the customers wait as long as before.",
     "In this video, you split data over servers, and you choose the value that decides.",
     open={"problem": "The payments are split over four servers. But all new payments go to one of them, and the three others do nothing.",
           "topic": "Split data by the question", "promise": "You split the same payments in three ways. You say which question gets easy and which one gets hard. And you find the value that sends all to one place."})
step("Equal disks, unequal work",
     "The name card of Alice, “Fernpay, card payments for shops”. A card machine; a payment becomes one row in a small table: 6001, shop 12, 50 dollars, 5 October. Then four equal computers with the PostgreSQL logo, 1 to 4. The screen of Alice, first graph, “disks, in terabytes”: 5, 5, 5, 5, green. A second graph comes beside it, “of 100 new payments”: 0, 0, 0, 100, the last bar red; server 4 gets hot, and the servers 1 to 3 get small moons. At the last sentence, a calendar page falls on the second graph and hides it: “nobody looked”.",
     "Alice works at Fernpay, a company that takes card payments for shops.",
     "Each payment is one row in a table. A database server is a computer that keeps such tables.",
     "Alice has four of them. She opens the graph of the disks: five terabytes on each. Perfect.",
     "Then she opens the graph of the new payments.",
     "Of one hundred new payments, one hundred go to server four.",
     "For four days, nobody looked at this graph, because the full disk was the problem before.")
step("Why split at all?",
     "A calendar page: “September”. One single server. First a disk as a glass of 20 TB: the payments of a year fill it up to the edge, “20 of 20 TB”, and the next one does not fit, red. Then a clock: 12:00, and a gate at the server: 20,000 small green payments come in each second, each one changes ten small rows, 8,000 go through, and a queue grows in front of the gate, red. Two cards stay: “20 of 20 TB: full”, “20,000, and 8,000 go through”.",
     "Why did she split at all? In September, Fernpay had one server, and it had two limits.",
     "The first one is the disk. The payments of one year need twenty terabytes, and now it is full.",
     "The other one is the work. At noon, twenty thousand payments come in each second.",
     "Each payment changes ten rows. So this server saves eight thousand in a second, and not more.",
     "So the others wait, and the queue gets longer and longer.")
step("Does a copy help?",
     "The server of step 3, and a second one beside it with the sign “copy”. All rows come over: 20 of 20 TB beside 20 of 20 TB, two full glasses, red. Then the gate: a payment goes into the server, and the same payment goes on to the copy; both counters run with the same numbers: 20,000 and 20,000. The real lines of the test, two consoles “server 1” and “copy of server 1”: new_payments, 45368 and 45368. Last, blue question cards go to the copy, a green tick; green payment cards, a red cross.",
     "Does a copy help? A copy is another server with the same rows.",
     "The same rows need the same space, so the disk of a copy is full too.",
     "And a copy follows each change, so it must save all new payments too.",
     "In a test, Alice counts on both sides. The copy saved the same number as the first server.",
     "So copies help when many people ask questions. They do not help with too many new rows.")
step("Cut the rows",
     "The table of payments as a long sheet, and a pair of scissors cuts between the rows, never through a row. The four pieces go to four servers; one single row lights up: it is on server 3, and on no other. Then the sums: 20 TB : 4 = 5 TB; 20,000 : 4 = 5,000, each with a green tick, and a small yellow card “if it is equal”. The name “shard” at a piece. Last, one payment row with five values: payment, shop, invoice, amount, date; a magnifying glass goes from one value to the next, with a question mark and the name “shard key”.",
     "So Alice must cut the rows. Each payment goes to one server, and only to this one.",
     "Twenty terabytes on four servers are five for each. Now each disk has much space.",
     "Twenty thousand payments on four servers are five thousand for each. One server can save them.",
     "But this is true only if each server really gets the same.",
     "The rows of one server are called a shard.",
     "Which row goes where? One value of the row decides it. This value is called the shard key.")
step("Four desks",
     "A school hall, soft 3D. Four desks with a teacher behind each one, and many parents. Signs on the desks: “A to F”, “G to L”, “M to R”, “S to Z”. At the word, many parents with an S on their paper go to desk four, a long queue, red; at desk two, the teacher yawns. Then the signs turn around: “00 to 24”, “25 to 49”, “50 to 74”, “75 to 99”; each parent holds a telephone with the last two digits lit up; the parents go to four equal queues, green.",
     "Think of the first day at a school. Hundreds of parents stand in the hall, before four desks.",
     "Who goes to which desk? One idea is the first letter of the family name.",
     "But this year, many names begin with S. So desk four has a long queue, and desk two has none.",
     "Another idea is the telephone number. Only the last two digits count.",
     "Zero to twenty-four goes to desk one, twenty-five to forty-nine to desk two, and so on.",
     "These digits say nothing about the family, so they are mixed well. Now all four queues are equal.")
step("All families from A to C",
     "The same hall. A speech bubble of the head teacher: “All families from A to C, please”. First with the letters: desk one lights up, three parents step out, green. Then the signs turn to the digits: the same three parents stand at three different desks, and the head teacher walks to all four; a counter: 4 desks. Then the lines between the two worlds: family = payment, desk = server, letter or digits = shard key. At the last sentence, the clock in the hall stops at 10:00, the hall is empty; beside it, small payments run on and on.",
     "Then the head teacher needs all families from A to C.",
     "With the letters, this is easy. All of them stand at desk one.",
     "With the telephone numbers, they can stand at any desk. So somebody must ask all four.",
     "One way makes the queues equal. The other one makes this question easy.",
     "A family is a payment, a desk is a server, and the letter or the digits are the shard key.",
     "One thing is different. This day at school ends, but new payments come for ever.")
step("Who knows the server?",
     "Back at Fernpay. A payment with a question mark stands before four servers. The servers have closed eyes: “I know only my own rows”. In front of them the program, a card with code, as in an editor: int serverFor(LocalDate day) { return (day.getMonthValue() - 1) / 3 + 1; }. Below it a calculation that runs two times, each part at its word: “3 March: month 3: 3 - 1 = 2; 2 / 3 = 0; 0 + 1 = server 1”, and “5 October: month 10: 10 - 1 = 9; 9 / 3 = 3; 3 + 1 = server 4”. The two payments go their ways. A small card: “a whole number: 2 / 3 is 0”.",
     "Back to Fernpay. A payment comes in. Who knows its server?",
     "Not the servers. Each one is a normal database, and it does not know the three others.",
     "The program knows it. It has one small function: a date goes in, and a server comes out.",
     "March is month three. Minus one is two. Divided by three is zero: only whole numbers count.",
     "Plus one: server one.",
     "October is month ten. Minus one is nine, divided by three is three, plus one: server four.",
     "So each server gets three months.")
step("Why the date?",
     "Twelve small tables in one old server, each with the name of a month; they go over in groups of three to the servers 1 to 4. Then the console “the program”: a question, “all payments of 3 March”; only server 1 lights up, and four payments with this date come out: 2001, 2002, 2003, 2004, green. The name “range” as a bracket from “3 March, 00:00” to “3 March, 24:00”. Last, one old month table gets grey and goes into a paper basket at once: the real line DROP TABLE, Time: 1.824 ms; beside it DELETE 169864, Time: 54.839 ms.",
     "This was not a stupid idea. In the old database, each month had its own table.",
     "So Alice only had to move tables: three of them to each server.",
     "And some questions get easy. All payments of the third of March? The program asks only server one.",
     "Such a question is a range: all values from here to there. Neighbours in time live together.",
     "Old months go away quickly too: one command throws a full table away.",
     "This way to split is called a split by range.")
step("Twelve cards",
     "The desk of Alice with white paper cards, and four boxes of paper with the numbers 1 to 4. Twelve cards, each one with three lines: “6001, shop 12, 5 October”, “6002, shop 42, 5 October” and so on to 6012. The first card goes through the small function of step 8: “month 10, server 4”, and falls into box 4. Then the next one, and then all the others quickly: box 4 is too high, red; the boxes 1 to 3 hold only the four grey cards of 3 March in box 1. Last, a calendar turns to January: the same pile grows in box 1.",
     "Now Alice takes twelve payments of today, and writes them on paper cards.",
     "Each card has the payment number, the shop, and the date. She asks the function for each one.",
     "Month ten, server four. Month ten, server four. All twelve go to the same server.",
     "This is no accident. People pay today, so each new payment has the newest date.",
     "A value that grows with the time sends all new rows to one place.",
     "In January, this place is server one. The fault moves, but it does not go away.")
step("Why the test was green",
     "The console “test on a laptop”, four small servers. A switch with two positions: “days: year” and “days: today”. First “year”: many small payments with dates of all months fly to all four; the real lines: of 100 new: 24.6, 25.2, 25.0, 25.2, and 17 still wait, green. Then the hand turns the switch to “today”: all payments go to server 4; the real lines: 0.0, 0.0, 0.0, 100.0; saved 6,465 in a second; 85,343 still wait after 10 s, red. Above it, always the same: 15,000 come in each second.",
     "But Alice made a test before. Why did it not show this?",
     "She loaded the payments of a full year, all months at one time.",
     "She runs it again on a laptop, with four small servers and fifteen thousand payments in a second.",
     "With days from the full year, each server gets one quarter of them, and nobody waits.",
     "Then she changes one thing: all payments are from today.",
     "Server four saves about six thousand in a second. After ten seconds, over eighty thousand wait.")
step("A number from a text",
     "A payment card 6001 goes into a small machine with the sign “hash”; out comes the number 59,928. Then 6002: 19,201. Then 6003: 31,435. On a line from 0 to 65,535 the three results stand far from each other; the three inputs stand side by side on a small line above. Then 6001 goes in again: 59,928, the same place, a green equals sign. In the corner a small label “the first two bytes of MD5”.",
     "So the shard key must not grow with the time. Alice tries the payment number.",
     "But this number grows too: 6001, 6002, 6003. So she mixes it first.",
     "A hash function takes a text, here the digits 6001, and makes a number from it.",
     "Here, 6001 gives 59,928. The next payment, 6002, gives 19,201.",
     "But the same text gives the same number each time. So the program finds the payment again.")
step("Divide by four, and look at what is left",
     "The number 59,928. All digits but the last two get grey: 28. Below it seven rows of four points, and nothing is left: “left: 0”, plus 1 = server 1, and the card 6001 goes there. Then 19,201: only 01 stays; no full row of four, one point is left: “left: 1”, plus 1 = server 2, and the card 6002 goes there. Then the editor with the function of step 8: the old line gets grey, and the new one comes: int serverFor(long payment) { return hash(payment) % 4 + 1; }. The sign % gets a small label: “what is left after the division”.",
     "Now this hash must become a server: one, two, three or four.",
     "Divide it by four, and look at what is left. It is always zero, one, two or three.",
     "Look only at the last two digits. This is enough, because one hundred is twenty-five times four.",
     "The first hash ends with twenty-eight, seven times four. Zero is left. Plus one: server one.",
     "The next hash ends with zero one. One is left. Plus one: server two.",
     "In the program, one line changes. This way is called a split by hash.")
step("The same twelve cards",
     "The desk with the four boxes again; the pile of box 4 gets up, and each card flies to its new box: box 1: 6001, 6010, 6011, 6012; box 2: 6002, 6005; box 3: 6004, 6006, 6007; box 4: 6003, 6008, 6009. The counts 4, 2, 3, 3. Then four bars for 10,000 payments: 2,532, 2,452, 2,479, 2,537, green. Then the load test, “today”: 25, 25, 25, 25 of 100, and 18 still wait. Last, a small row “6004, 6008, 6012 ...”: with the number alone all fall into box 1, red; through the hash they spread, green.",
     "The same twelve cards: four go to server one, then two, three, and three.",
     "With so few cards, this is not quite equal. With ten thousand, each server gets about one quarter.",
     "In the load test with payments of today, each server has work now, and no queue grows.",
     "Why not divide the payment number itself? This works only when all numbers are used.",
     "If all numbers come in steps of four, the same is left each time. So all go to one server.")
step("One question, four servers",
     "The four grey cards of 3 March leave box 1, and each one goes to another box: 2004 to box 1, 2003 to box 2, 2002 to box 3, 2001 to box 4. The question “all payments of 3 March” goes from the program to all four servers at the same time; three answers come back at once, the one of server 3 comes late; only then the program adds up. A stopwatch: one server: 0.7 ms; four servers: 211 ms, red. The label at server 3: “waits 200 ms, on purpose”.",
     "And the four payments of the third of March? Now each one is on another server.",
     "Nothing in a hash says March. So the program must ask all four servers.",
     "It asks them at the same time, adds up the answers, and waits for the last one.",
     "In a test, server three answers two hundred milliseconds late, on purpose.",
     "By date, the program does not need this server, and the answer comes in one millisecond.",
     "By hash, it needs all four. The answer takes more than two hundred: the slowest server decides.")
step("Paid two times",
     "A card machine in shop 42, and an invoice “1007, 50 dollars”. A finger taps two times; two payments come: 6013 and 6014, both with the invoice 1007. Through the hash: 6013 goes to server 4, 6014 to server 1. Two consoles, “server 4, a test” and “server 1, a test”: INSERT 0 1, and INSERT 0 1. In each server the rule “one shop, one invoice” looks around: only its own rows, no other one. A bank card with “- 50” and “- 50”, red.",
     "A split by hash also breaks a rule.",
     "At Fernpay, each invoice of a shop can be paid only one time. The database checks this.",
     "Now a customer taps two times. Two payments come in, with two numbers, for the same invoice.",
     "The hash sends one of them to server four, and the other one to server one.",
     "Each server looks at its own rows, finds no such invoice, and says: saved.",
     "The customer pays two times, and no server shows an error.")
step("The ten questions of the app",
     "A sheet of paper, and Alice writes. Ten short lines come, one after the other, and in nine of them the word “shop” gets blue: save a payment of a shop; its payments of one day; its sum of March; one of its payments; give money back; was this invoice paid?; its 20 largest payments; its full year; the money that it gave back; and the last one: all shops, 3 March, for the bank. A counter: 9 and 1. Beside the last line a moon: “one time each night”.",
     "The date was wrong, and the payment number was wrong too. What is right?",
     "Alice writes down what the app asks. How much did this shop earn in March?",
     "Was this invoice of the shop paid already? Which were its largest payments?",
     "It also saves payments, and gives money back.",
     "She finds ten questions. Nine of them name one shop.",
     "Only the last one does not. The bank needs all payments of one day, one time each night.")
step("By shop",
     "The function of step 13 in the editor; one line changes: int serverFor(int shop) { return hash(shop) % 4 + 1; }. “shop 42”: 41,424, ends with 24, left: 0, server 1. The twelve cards fly again: box 1: the three cards of shop 42; box 2: shop 23, shop 61; box 3: shop 12, 12 and 300; box 4: shop 15, 15, 55, 90. The counts 3, 2, 3, 4. Then a question “the sum of March, shop 42”: one server. Then the payments 6013 and 6014 again, both to server 1: INSERT 0 1, green, and ERROR: duplicate key value violates unique constraint; the finger taps two times, and the bank card shows only one “- 50”.",
     "So the shop becomes the shard key. Again, only one line of the program changes.",
     "The hash of shop 42 ends with twenty-four. Divided by four, zero is left. Plus one: server one.",
     "The twelve cards go to the four servers again: three, two, three, and four.",
     "All nine questions about a shop need only one server now.",
     "And the two taps of the customer? Both come to one server now, and it refuses the later one.")
step("What is hard after each split",
     "Three small scenes side by side. First: the question of the bank goes to all four, four sums come back: four small sheets with a sum sign, and the program adds up. Then: shop 12 on server 3 and shop 42 on server 1 with an arrow “money”; server 1 says saved, server 3 goes dark: half a change, red; a card “two-phase commit”. Then: each server gives its 20 largest payments, 80 come together, and 20 stay.",
     "The tenth question still needs all four servers. At night, one time, this is fine.",
     "But each split makes some things hard, because they need rows from two servers.",
     "Shop 12 sends money to shop 42. This changes a row on server three, and a row on server one.",
     "If one server stops in the middle, only half is done. So both need a way to agree.",
     "And the twenty largest payments of all shops? Each server gives its own twenty.",
     "Then the program chooses the best twenty of these eighty.")
step("One very large shop",
     "The console “test on a laptop”, split by shop: of 100 new: 30.5, 19.8, 23.3, 26.4. The bar of server 1 is higher, yellow. Then the inside of server 1: 239 small house fronts, all equal in size; then they get their true size: one of them, shop 42, gets very large: 13.4, and the others stay small. A scale: “239, 255, 254, 252 shops”, nearly level; below it a second scale with the payments, not level.",
     "Then Alice looks at the work again. By shop, server one gets thirty of one hundred new payments.",
     "Server two gets only twenty. Why?",
     "The hash gives each server about two hundred and fifty shops. But shops are not equal.",
     "In this test, the largest one is shop 42. It alone makes thirteen of one hundred payments.",
     "So a hash makes the number of the shops equal, and not their work.")
step("A list of the shops",
     "A sheet with two columns, “shop” and “server”. The shops stand in a row, the largest first: 42, 2, 3, 4, 5. Above the four servers, four bars. At each word a shop goes to the lowest bar: 42 to server 1, 2 to server 2, 3 to server 3, 4 to server 4, 5 to server 4 too; the sheet gets an entry for each one. Then the small ones come quickly, and all bars reach the same height: 25.0, 25.0, 25.0, 25.0; below them 243, 252, 253, 252 shops. The sheet lies in one small database, and two programs each get a copy of it; one old copy says “42, server 3”, and a payment goes to the wrong server, red; then its copy is equal again, green. Each program has the sheet beside it now, and the line: return list.get(shop);. At the last sentence, a fifth server comes, grey: on the left, with the hash, 7,947 of 10,000 small payments fly to another server, red; on the right, with the list, one shop moves over, green.",
     "So Alice does not let the hash decide. She makes a list: which shop lives on which server?",
     "She begins with the largest shop. Shop 42 goes to server one.",
     "The next three go to the servers two, three and four.",
     "From then on, each shop goes to the server with the least work.",
     "In the end, each server has one quarter of the payments.",
     "The list is a small table in one database. Each program keeps a copy of it in its memory.",
     "All copies must be equal. With an old list, a payment goes to the wrong server.",
     "With a hash, a fifth server moves eight of ten payments. With the list, only the shops you choose.")
step("A server of its own",
     "A poster in the window of shop 42: “Sale, 27 November”. The console “test on a laptop”: its bar grows from 2,000 to 5,000 payments in a second. In the test, server 1 gets red; the small shops beside shop 42 wait: 662, 650 and 583 ms in three tests. Then a fifth server comes, still empty; the old payments of shop 42 go over, and a green tick says that both sides are equal; only then, in the list, the entry “42, server 1” turns into “42, server 5”; the small shops: 2.1 ms, green; server 5: 83 percent busy, green. Last, a shop that is larger than a server, and a pair of scissors: “another video”.",
     "In November, shop 42 plans a sale: more than two times its normal payments.",
     "In a test of this sale, server one is at its limit. Its small shops wait over half a second.",
     "So the large shop needs a server of its own.",
     "First, all old payments of the shop go there too. Then one entry changes: shop 42, server five.",
     "Now a payment of the small shops takes two milliseconds again, and the sale runs too.",
     "And a shop that is too large for a full server? It must be cut itself. This is another video.")
step("The old payments must move",
     "The real servers, still by date. Two moments on a time line. First “tonight”: a new payment comes; the program looks with a magnifying glass for its invoice at the old place, server 1 to 4 by date: not there, green; only then it goes through the list to the server of its shop. Then many go this way, and the queue at server 4 goes away. Then a small worker takes the old payments of one shop after the other, and brings them to the server of the shop. A question about shop 15 goes to both places, old and new. Then the console “test”: by_date 2000000 payments, 100968838 dollars; by_list 2000000 payments, 100968838 dollars; all 1000 shops are equal, green. Only then the old tables get grey. On each real server, a glass shows the old and the new tables side by side, “5 TB and 5 TB, of 20”.",
     "But the real payments still lie by date. Who brings them to their new places?",
     "First, the program checks each invoice at the old place. Then it saves at the server of the shop.",
     "Now the queue at server four ends at once.",
     "Then a program moves the old payments, shop after shop, in the quiet hours.",
     "Until a shop is ready, each question and each invoice check must look at the old place too.",
     "In a test, Alice counts before and after: two million payments, and the same sum for each shop.",
     "Only then, she deletes the old tables. A full move has more traps, and another video shows them.")
step("Three ways and ten questions",
     "One table with three rows and three columns. Head: “shard key”, “new payments”, “questions for one server”. Row “date”: all to one, red; 4 of 10. Row “hash of the payment number”: equal, green; 3 of 10, red. Row “shop, with the list”: equal, green; 9 of 10, green. Each cell comes at its word. Last, the sheet with the ten questions slides beside the table, and its blue word “shop” points at the last row.",
     "By date, four of the ten questions need one server. But all new payments go to the same one.",
     "By the hash of the payment number, the work is equal. But only three questions need one server.",
     "By shop, nine questions need one server, and with the list, the work is equal too.",
     "For another app, another way can be better. Your questions decide, and not the servers.")
step("All parts in one picture",
     "One map: on the left a card machine of shop 42; in the middle the program with the list; on the right the servers 1 to 4 in a column, server 5 below them with a dashed line, and a small copy behind each server. Each way lights up at its word: payment to the program; a look into the list: 42, server 1; the payment to server 1; its rule “one shop, one invoice”; the question of the bank to all four, and four answers back; the copies behind the servers.",
     "A payment of shop 42 comes to the program.",
     "The program looks into its list, and finds server one.",
     "Only server one saves the payment, and it checks the invoice.",
     "The question of the bank goes to all servers, and the program adds up the answers.",
     "And each server still needs a copy, because a computer can break. The split does not replace it.")
step("When you do not split",
     "A stair with four steps, each one lights up at its word: 1 “a larger server”: the console “test on a laptop, one server”: 4 processors, 27,746 payments in a second, with a small label “one row for each payment”; 2 “a table for each month, in one database”, with the invoice 1007 in September and again in October, yellow; 3 “old months in files”: two blocks, “in the table: 29 MB” and “in a packed file: 2.2 MB”; 4 “split”, small and far up. At the first sentence a small counter of a normal shop app: “20 in a second”.",
     "Most apps never need a split. In a test, one larger server saved 27,000 simple rows in a second.",
     "At Fernpay, each payment changes ten rows, so there, one server was too small.",
     "So first, take a larger server. It is one computer, and all questions stay easy.",
     "Then give each month its own table, in the same database. Old months go away with one command.",
     "But then, the database checks an invoice only inside one month. So the program must check more.",
     "Or put old months into files. In the test, a file needs less than one tenth of the space.",
     "Split only when the largest server that you can get is too small.")
step("Dos and don’ts",
     "Two cards: Do with three rows, and Do not with three rows.",
     "Do write down your questions first, because the shard key must be in most of them.",
     "Do test with the payments of today, because a full year hides a busy server.",
     "Do look at the work of each server, and not only at the disks, because equal disks can hide it.",
     "Do not split by a value that grows with the time, because all new rows go to one server.",
     "Do not choose a hash only because it is equal, because most questions can need all servers.",
     "Do not split early, because each split makes your rules and your questions harder.")
step("The same graph, now equal",
     "The desk of step 1, Alice calm now. Her screen shows the same four small graphs, “new payments”: 25, 25, 25, 25, green. A clock: 12:00, and no queue. Behind the scene again: the pipe with four arms, and four tanks that rise together. Your turn: a white sheet with ten empty lines, and a question mark at the first column.",
     "Some weeks later, Alice opens the same graph. Each server gets twenty-five of one hundred.",
     "It is noon, and nobody waits.",
     "Now it is your turn. Take your busiest table, and write down the ten questions of your app.",
     "Which value do most of them name? This is your best idea for a shard key.",
     "Then ask one more thing: where do all rows of today go?",
     "If they all go to one place, take another value.")

story = {
 "slug": "shard-01", "lesson": "shard-01", "title": "Split data by the question", "style": 2,
 "claim": "When you split data by time, all new rows go to one server. So choose the shard key from the questions of the app, and look at the work of each server.",
 "idea": "Alice splits the payments of a year over four servers, three months for each. The disks are equal, but each new payment has the date of today, so one server gets all the work. Parents before four desks at a school show one time, in steps 6 and 7, the two ways to split and the price of each. Then the same twelve payment cards go through three ways: by date, by the hash of the payment number, and by shop. Alice writes down the ten questions of the app, and nine of them name a shop. One very large shop needs a list, and later a server of its own. In the end, the graph of the opening is equal.",
 "map": [["A payment", "A family"], ["A server", "A desk"], ["The shard key", "The first letter, or the last two digits of the telephone number"], ["A range question", "All families from A to C"]],
 "limits": [
  "The day at the school ends. New payments come for ever, and with a range by date, they always come at the same end.",
  "In step 26, one server with four processors saved 27,746 payments in a second. There, a payment is one new row on a quick disk. At Fernpay, each payment changes ten rows, for example the balance of the shop and the list of its invoices.",
  "Fernpay, its twenty terabytes, the twenty thousand payments in a second, the ten rows for each payment, the eight thousand of one server and the disk of twenty terabytes are an example. Each of the four servers has such a disk too. So in step 23, it has space for the old and the new tables. In the test, 2,000,000 payments with their indexes need about 180 bytes each. So twenty terabytes are about one hundred billion payments.",
  "Would a real team do this? Yes: a table for each month is a normal advice for large tables, and the step to three months on each server is small. The same mistake comes with each value that grows: a payment number in ranges, or an identifier that begins with the time.",
  "Fernpay keeps one year. On the first of October, server four had October to December of the year before. Four days of new payments are about one hundredth of a year, so the disks still look equal.",
  "All tests ran with PostgreSQL 18.7 in Docker on one Mac, with 0.7 of a processor for each server, 1,000 shops and 2,000,000 payments. The network between them costs nearly nothing. The proportion is the one of the story: 15,000 payments come in, and one server saves about 6,000.",
  "The sizes of the shops follow a curve: the largest has 13.4 of 100 payments, the next one half of it, then one third. Real shops have other sizes, but some are always much larger than the others.",
  "The hash of this film is the first two bytes of MD5, a number from 0 to 65,535, because it is short enough for the head. Real systems take more bytes.",
  "The servers have the numbers 1 to 4. So the program adds one to what is left after the division.",
  "With a fifth server and a division by five, 7,947 of 10,000 payments get another server. The video about moving data shows better ways. With the list, only the shops move that you choose.",
  "On the test data, four servers together are sometimes quicker than one, because each has less to read. The price is the work of four servers for one question, and the wait for the slowest one.",
  "The old database had a table for each month. Such a database checks the invoice only inside one month. Two taps nearly always come in the same month, so the rule worked for them.",
  "In step 16, the two payments have different numbers, because the app gives each tap a new one. A better app sends the same number again, but then, a program must still check it.",
  "In step 23, the test moved all payments while nobody paid. Payments that change during the move are the hard part, and they were not tested.",
  "The list must be equal in all programs, and the database with the list needs a copy and a backup. In a program with an old list, the invoice check looks at the wrong server too. How a change of it comes to all of them is a part of the video about moving data.",
  "The sale in step 22 is a test: 18,000 payments come in each second, and 5,000 of them are from shop 42. Without the sale, it makes 2,000 in this test. At Fernpay, 13.4 percent of 20,000 are about 2,700. In the test, server five was empty at the start, and no old payments were moved.",
  "All names, amounts, numbers and the company are invented."],
 "poster": "1.9",
 "say": {"PostgreSQL": "post gress", "Fernpay": "Fern pay", "6001": "six thousand one", "6002": "six thousand two", "6003": "six thousand three", "27,000": "twenty-seven thousand", "59,928": "fifty-nine thousand, nine hundred and twenty-eight", "19,201": "nineteen thousand, two hundred and one", "shop 42": "shop forty-two", "Shop 42": "Shop forty-two", "Shop 12": "Shop twelve"}, "fine": [],
 "view": {"open": [1], "analogy": [6, 7], "back": [2, 3, 28], "job": [2, 8, 10, 11, 13, 16, 17, 18, 20, 21, 22, 23], "where": [5, 25], "when": [26], "dos": [27],
  "hard": {"why split, and no copy": [3, 4, 5], "who knows the server": [8], "by date": [9, 10, 11], "by hash": [12, 13, 14, 15, 16], "by shop": [17, 18, 19], "one large shop": [20, 21, 22], "the move": [23], "the choice": [24]}},
 "steps": S}
F = ROOT / "videos/films/shard-01"
F.mkdir(parents=True, exist_ok=True)
(F / "story.json").write_text(json.dumps(story, ensure_ascii=False, indent=1) + "\n")
(F / "commands.txt").write_text("""INSERT INTO payments (id, shop_id, invoice, amount)
VALUES (6013, 42, 1007, 50);

INSERT INTO payments (id, shop_id, invoice, amount)
VALUES (6014, 42, 1007, 50);

SELECT sum(amount) FROM payments WHERE shop_id = 42
AND paid_at >= '2026-03-01' AND paid_at < '2026-04-01';

SELECT sum(amount) FROM payments
WHERE paid_at >= '2026-03-03' AND paid_at < '2026-03-04';

DROP TABLE m_2025_10;
""")
print(len(S), "steps,", sum(len(l.split()) for s in S for l in s["lines"]), "words")
