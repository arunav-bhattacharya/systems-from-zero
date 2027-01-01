#!/usr/bin/env python3
"""The script of the film of txn-01, "The sum is wrong only at night". Run: python3 brief/gen/txn01_film.py
It writes videos/films/txn-01/story.json and commands.txt. Each output that the film shows is in brief/runs/txn-01: film.log (the work by hand with two
consoles), nights.log (ten mornings, one hundred nights, and the repair of the old reports), refused.log (Serializable under load, and the calls to the bank) and
extra.log (one query for the sum)."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
S = []
def step(title, picture, *lines, **k): S.append({"title": title, "picture": picture, **k, "lines": list(lines)})

step("The sum is wrong only at night",
     "Grace at her desk, many folders on the shelf behind her. Her screen: “night report, 02:00, all accounts: 99,980 dollars”, red, and below it “morning, 09:00, all accounts: 100,000 dollars”, green. Behind the scene: two rooms side by side from the front, like on a photo, a front room and a back room with boxes. Two boxes are on their way between them, outside both rooms, in red. Expected: “100,000 dollars”. Wrong: “99,980 dollars”. At the title, a photo frame closes round both rooms in one moment, and all ten boxes stand in a room, green.",
     "Each night at two, a report adds up the money in all accounts.",
     "The money only moves from one account to another. So the sum must stay the same.",
     "But on many nights, some dollars are missing. Last night, it was twenty.",
     "In the morning, Grace starts the same report again, and the sum is right.",
     "No error, and nobody took the money.",
     "In this video, you read many rows as they are at one moment. Your tool is a transaction.",
     open={"problem": "A report adds up all accounts each night. On many nights, some dollars are missing. In the morning, the same report is right.",
           "topic": "Transactions and their levels", "promise": "You make many steps count as one. You say what each level lets through. And you safely repeat a transaction that the database refused."})
step("What the report does",
     "The name card of Grace, “Fernpay, an app with your money”. A table with the columns customer, name, balance; two rows light up: Ivy, main, 50 and Ivy, savings, 50; a small portrait of Ivy. The table gets long: “1,000 customers, 2 accounts each, 50 dollars in each”, and the sum: 2,000 x 50 = 100,000. Beside it a bank building: 100,000, and an equals sign. Then a printer: for each row, one small question goes to the database, and one page comes out: first a pile “main”, then a pile “savings”, and below them the line “sum”. At the last sentence, the one query SELECT sum(balance) FROM accounts stands beside the piles: it gives one number, and no pages.",
     "Grace works at Fernpay. In its app, a thousand customers keep their money.",
     "An account is one row in a table, and its balance is the money in it.",
     "Ivy, for example, has fifty dollars in her main account, and fifty in her savings.",
     "All accounts together have one hundred thousand dollars. The same sum lies at a bank.",
     "The report prints a page for each account. So it reads one account after the other.",
     "First come all main accounts, then all savings. At the end, it adds up what it printed.",
     "One query for the sum alone is easy. But the office needs each page too.")
step("Grace builds the night",
     "The console “test on a laptop”. First a sun: the real lines of the ten mornings, 100,000, ten times, green. Then a moon and a clock, 02:00. A list “planned transfers”: “Ivy: 20 dollars, from savings to main”, and many more lines below it. A time line of 4 seconds for the report, and small coins fall on it, about one in each 2 seconds. Then the real lines of the nights 1, 2 and 3: 99,955, 99,970, 100,010, each at its word, red. An arrow down and an arrow up beside them. Last, a magnifying glass moves from the money to the report.",
     "Grace starts the report on ten mornings. Each sum is one hundred thousand.",
     "What is different at night? At two, Fernpay also starts the planned transfers.",
     "Ivy, for example, wants twenty dollars from her savings in her main account.",
     "So Grace builds the night on a test computer. The report needs four seconds for all accounts.",
     "One transfer starts about each two seconds. So this is two for each report.",
     "Now the sums are 99,955, then 99,970, and then 100,010.",
     "Sometimes too little, sometimes too much. So maybe only the sum is wrong.")
step("Fifty plus thirty is eighty",
     "Two consoles side by side, both “test”. Left “first console: the report”, right “second console: Ivy”. Above them the two accounts as two cards: main 50, savings 50. Left: SELECT balance FROM ivy WHERE name = 'main'; 50. Right: the two UPDATE lines and COMMIT; 20 dollars go from the card savings to the card main: 70 and 30, and a small sum: 100, green. Left: the same query for savings: 30. Below the left console a paper: 50 + 30 = 80, red. Last, the 20 dollars with a question mark beside the paper; two small marks on a time line: “read main”, then “transfer”, then “read savings”.",
     "Grace makes it small: only the two accounts of Ivy, and two consoles.",
     "In a console, you type commands for the database.",
     "The first console plays the report. It reads the main account: fifty.",
     "Now the second console plays Ivy. It moves twenty dollars from savings to main.",
     "Seventy and thirty is still one hundred.",
     "Then the first console reads the savings: thirty.",
     "Fifty plus thirty is eighty. It read main before the money came, and savings after it went.")
step("Fifty plus seventy is one hundred and twenty",
     "The same two consoles and the two cards, both 50 again. Now the coins go from main to savings: 30 and 70. Left: main 50, then savings 70. The paper: 50 + 70 = 120, red; the same 20 dollars light up in both numbers. Then the time line of the report: 0 s to 4 s; Ivy’s main at 0, Ivy’s savings 2 s later, a yellow field between the two marks. Three transfers fall on the line: one before the field, green, one in the field, red, one after it, green. Last, the same line with a sun, and no transfer on it.",
     "Grace sets both accounts to fifty again, and turns the transfer around.",
     "The first console reads main: fifty. Then twenty dollars go from main to savings.",
     "Savings has seventy now. Fifty plus seventy is one hundred and twenty.",
     "The first console counted the same twenty dollars two times.",
     "The real report reads the savings of Ivy two seconds after her main account.",
     "Only a transfer in these two seconds makes the sum wrong. All others do no harm.",
     "In the morning, no planned transfer runs, so the sum is right.")
step("Two rooms with boxes",
     "A house with two rooms, soft 3D, seen from the front: a front room and a back room, five boxes in each. A person with a notepad stands in the front room, and writes 5. The person walks along the corridor to the back room; at the same time, a helper carries two boxes past, from the back room to the front room. In the back room stand three boxes; the notepad: 5 + 3 = 8, red. Last, the full house from above: seven and three boxes, 10, green.",
     "Think of a house with two rooms, a front room and a back room. Five boxes stand in each.",
     "Somebody asks: how many boxes do you have? You begin in the front room, and count five.",
     "Then you walk to the back room. At the same time, a helper carries two boxes to the front.",
     "In the back room, you count three. Five plus three is eight.",
     "But nobody took a box out of the house. It still has ten.",
     "You counted right, two times. But you counted at two different moments.")
step("One photo of both rooms",
     "The same house from above. A camera over it: a flash, and a photo with five and five boxes falls out. The person counts on the photo with a finger, slowly, while the helper goes on below: 5 + 5 = 10, green. Then a new photo: the two boxes are in the hands of the helper in the corridor, in no room, red. Then two cards: “1 a photo of one moment”, “2 a move that is complete, or did not happen”. Last, the photo lies still, and beside it a table row with a pencil that changes a number.",
     "You cannot stop the helper. So you take one photo of both rooms from above.",
     "Now you can count slowly, because a photo does not change.",
     "But what if the helper is on the way at this moment? Then the two boxes are in no room.",
     "So you need two things. The first one is a photo of one moment.",
     "And each move must be complete in it, or not there at all.",
     "A database can do both. But a photo is only for your eyes.",
     "A database also changes its rows, and then it must sometimes say no.")
step("The program dies in the middle",
     "The console “first console, test”, and the two cards main 50, savings 50. The word “transfer” opens into two lines: “savings - 20” and “main + 20”. The first line runs: UPDATE 1; savings 30. Then a red flash, and the console goes dark: “killed”. The second line stays grey. A new console comes: main 50, savings 30; the sum 80, red. The 20 dollars fall through a gap between the two lines. Last, a small clock runs, and nothing comes back.",
     "Grace begins with the move, and plays a transfer by hand. For the database, it is two changes:",
     "Savings minus twenty, and then main plus twenty.",
     "What if the program dies between them? Both accounts have fifty again, and she tries it.",
     "She makes the first change, and kills the program. A new console shows fifty and thirty.",
     "This time, eighty is the right sum. Twenty dollars are really gone.")
step("Both changes, or none",
     "The same console and cards, both 50 again. Typed: BEGIN; a bracket opens on the left of the lines. UPDATE: savings 30 in this console, the card outside gets a pencil number 30 beside the 50. A red flash, “killed”. A new console: main 50, savings 50, green; the pencil number is wiped away. Then the same again without the flash: BEGIN, two UPDATE lines, COMMIT; the bracket closes, both cards change together: 70 and 30, green. The name “transaction” at the bracket, and a small label “atomic: all or nothing”.",
     "So both changes must happen, or none of them. Grace puts the twenty dollars back.",
     "Now she writes BEGIN first: from here on, all changes belong together.",
     "She takes twenty dollars out of the savings, and this console reads thirty.",
     "Again she kills the program, and opens a new console. Fifty and fifty!",
     "Then she does it with no crash: BEGIN, both changes, and COMMIT. Now they stay.",
     "Such a group is a transaction. All of it happens, or nothing. The word for this is atomic.")
step("Who takes the minus back?",
     "The dead program on the left, grey, and the database on the right. The cable between them breaks; the database looks at the open bracket with no COMMIT, and wipes the pencil number 30 away. Then the computer of the database goes dark too, with an open bracket; it starts again, and its log comes as a paper strip: one line “savings - 20”, and below it an empty place with a dashed frame, “no COMMIT”; the line gets grey (PostgreSQL writes no line for BEGIN); cards 50 and 50, green. Last, a letter “COMMIT: yes” goes from the database to the program and gets lost, a yellow question mark at the program; a small card “transfer number 311”.",
     "Who took the minus back? Not the program, because it was dead.",
     "The database saw that the connection ended with no COMMIT. So it threw the change away.",
     "And if the database dies in the middle? Grace kills it too. It starts again, and reads its log.",
     "The log is a list of all changes on its disk. With no COMMIT there, a change does not count.",
     "One hard case stays: COMMIT works, but its answer gets lost. So the program does not know it.",
     "Then each transfer needs its own number, a key. Another video shows this.")
step("Nobody sees half a transfer",
     "Two consoles: “second console: Ivy” and “first console: another program”. Cards main 50, savings 50. Right: BEGIN; UPDATE savings, a pencil 30. Left: SELECT * FROM ivy: 50, 50. Right: UPDATE main, a pencil 70. Left again: 50, 50. Right: COMMIT; both pencil numbers turn into ink in the same moment. Left: 70, 30, green. Then a small line: “READ UNCOMMITTED: 50, 50” with a tick. Last, the card of step 7, “2 a move that is complete, or did not happen”, gets a green tick.",
     "Both accounts have fifty again. The second console writes BEGIN, and takes twenty out of savings.",
     "What do others see now? The first console looks at both accounts: fifty and fifty.",
     "The second one adds twenty to main. The first one still sees fifty and fifty.",
     "After COMMIT, it sees seventy and thirty, both at once.",
     "So no query sees half a transfer. PostgreSQL never shows a change before its COMMIT.")
step("BEGIN is not enough",
     "The editor with the code of the planned transfers: BEGIN, two changes, COMMIT, a green tick. Beside it the code of the report: a loop with queries, and no BEGIN. Grace adds BEGIN above and COMMIT below. Then two consoles: left BEGIN; main 50; right the transfer with its COMMIT: 70 and 30; left savings 30; the paper: 80, red, and a question mark at BEGIN. Then two small photos appear, one at each SELECT of the left console: the first shows 50 and 50, the second shows 70 and 30. The name “snapshot” at a photo. Last, the real answer: SHOW transaction_isolation; read committed.",
     "The planned transfers are transactions already. So they are not the fault.",
     "But the report has no BEGIN. So Grace puts its queries into a transaction too.",
     "She sets both to fifty, and tries it by hand. Main: fifty. Then the transfer comes, and commits.",
     "The report reads the savings: thirty. Eighty again! Why?",
     "Because the database makes a new photo for each query, and not for each transaction.",
     "Such a photo is a snapshot: all rows as they were committed at one moment.",
     "A new one for each query is the normal way of PostgreSQL. Its name is Read Committed.")
step("One snapshot for all",
     "The same two consoles, the cards 50 and 50 again. Typed: BEGIN ISOLATION LEVEL REPEATABLE READ; the last three words turn blue. SELECT main: 50; one photo appears, 50 and 50, and it stays pinned above the left console. Right: the transfer and COMMIT; the cards outside: 70 and 30. Left: SELECT savings; an arrow goes to the pinned photo: 50. The paper: 50 + 50 = 100, green. COMMIT, and the photo falls away. Last, a time line: BEGIN, then a small gap, then “first query” with the camera on it.",
     "The report needs one snapshot for all its queries. So Grace writes a longer BEGIN.",
     "Isolation level says: how much may this transaction see from the work of others?",
     "Both accounts have fifty again. At the level Repeatable Read, the first console reads main: fifty.",
     "Again the transfer comes, and commits. Then the first console reads the savings: still fifty.",
     "Fifty and fifty. The sum is one hundred!",
     "The snapshot comes with the first query, and not with BEGIN.")
step("One hundred nights",
     "The console “test on a laptop”, two reports side by side: “Read Committed” and “Repeatable Read”, with the real lines of the nights 1 to 4 and a small label “shortened”. Then one hundred small squares for each report: on the left, NWRONG get red, with an arrow down on NLOW and an arrow up on NHIGH; on the right, all one hundred are green. Then a row of the table with its old version behind it, grey: 30, and behind it 50; a small broom waits before the old version, as long as the report is open. Last, a clock with 6 h, red, and a high pile of old versions.",
     "In a test, two reports run side by side for one hundred nights.",
     "At Read Committed, NWRONGW sums are wrong: NLOWW too low, and NHIGHW too high.",
     "At Repeatable Read, all one hundred are right.",
     "So what is the price? To show old values, the database keeps old versions of its rows.",
     "While the report is open, nobody can clean them up.",
     "Four seconds do no harm. But a report of six hours leaves a large pile.")
step("Four promises: all or nothing, and your rules",
     "Four large letters in a row, A, C, I, D; only A is lit. At A: the killed console of step 9, 50 and 50, green; a yellow note below it: “the transfer did not happen. Try again”. Then C: the line of the table, CHECK (balance >= 0), typed by Grace some weeks ago; the console: UPDATE ... balance - 60 ...; the real ERROR: new row for relation \"ivy\" violates check constraint; green tick. Then BEGIN; savings - 20; main + 30; COMMIT: 30 and 80, sum 110, red; a note “no rule for the sum”.",
     "A database makes four promises. Their first letters are the word ACID.",
     "A is atomic: all changes, or none. But after none, somebody must try again.",
     "C is consistent: your rules hold. The table of Grace has one: no balance below zero.",
     "Both accounts have fifty again. She takes out sixty dollars, and the database refuses.",
     "Then she takes twenty out of savings, and puts thirty into main. This is saved!",
     "Nobody gave the database a rule for the sum. It knows only the rules that you wrote.")
step("Four promises: the others, and the disk",
     "The four letters, now I lights up: two people write at one table without touching each other; a dial with three positions below it, “level”. Then D: the console: BEGIN, two changes, COMMIT; at once a red flash, the database goes dark; it starts again: 70 and 30, green. Below D two small things: a disk, and a switch “wait for the disk: on”, real name synchronous_commit. Last, all four letters, and under each one a small grey line with what it does not promise: “not that it happens”, “only your rules”, “only as much as the level”, “only with a good disk”.",
     "I is isolated: others do not disturb you. The level says how far this goes.",
     "D is durable: after the answer to COMMIT, the change stays.",
     "From fifty and fifty, Grace makes a transfer, and kills the database right after COMMIT.",
     "It starts again, and she reads seventy and thirty.",
     "This needs a good disk, and a setting that waits for it.",
     "So the word ACID alone is not enough. You choose the rules and the level.")
step("Two programs write one number",
     "The card main: 50. Two small programs, left “+ 20” and right “- 10”. Small sum: 50 + 20 - 10 = 60, green. Both read 50. Left writes 70, COMMIT; the card: 70. Right writes 40, COMMIT; the card: 40, red; the +20 falls out. Then the same again with the sign “Repeatable Read”: the card 50; left writes 70; right wants to write 40, and the real line comes: ERROR: could not serialize access due to concurrent update; the card stays 70, and a small arrow goes back to the start of the right program. The name “lost change”.",
     "The report only reads. But what if two programs read a number, and then write it?",
     "Main has fifty. Twenty come in, and at the same moment, ten go out. Sixty is right.",
     "Both programs read fifty. The first one calculates fifty plus twenty, and writes seventy.",
     "The second one calculates fifty minus ten, and writes forty.",
     "At Read Committed, forty stays, with no error. The twenty dollars are a lost change.",
     "At Repeatable Read, the second program gets an error: this row changed after your snapshot.")
step("Each payment is right, and both are wrong",
     "Ivy’s bank card, and a note with the rule: “both accounts together: 50 dollars or more”. The cards main 50, savings 50. Two payments come at the same moment, “payment one: 40” and “payment two: 40”. At both, the same line: 50 + 50 = 100; 100 - 40 = 60; 60 is more than 50: yes, green. Payment one writes main 10; payment two writes savings 10; the two ways do not touch each other. COMMIT, COMMIT, with the sign “Repeatable Read”. The sum: 10 + 10 = 20, red, below a line at 50.",
     "Repeatable Read protects a single row. But some rules need more than one row.",
     "Ivy has a card. Its rule says: both accounts together must keep at least fifty dollars.",
     "Two payments of forty come at the same moment. Each one adds up: fifty and fifty, one hundred.",
     "One hundred minus forty is sixty. So each payment says: allowed.",
     "Payment one takes forty from main, and payment two takes forty from savings.",
     "No row has two writers. So both commit, also at Repeatable Read.",
     "Only ten and ten are left. Each payment was right, and together they break the rule.")
step("As if one after the other",
     "The same two payments, and a new sign “Serializable”. First the idea: the two payments stand in one line, one behind the other: payment one: 100 - 40 = 60, yes; payment two: 60 - 40 = 20, no. Then the two consoles for real, side by side: both read 100, both write; left COMMIT, green; right COMMIT, and the real line: ERROR: could not serialize access due to read/write dependencies among transactions; the number 40001 in a red frame. Two arrows that cross: from “payment two read main” to “payment one wrote main”, and from “payment one read savings” to “payment two wrote savings”; the two lines “one, then two” and “two, then one” both get a cross. Then payment two again from BEGIN: 60; 60 - 40 = 20: not allowed. Cards: main 10, savings 50, green.",
     "So Grace takes the strongest level. Its name is Serializable.",
     "It promises: the result is as if the transactions ran one after the other.",
     "The same two payments come again. Both read one hundred, both write, and payment one commits.",
     "Payment two says COMMIT, and gets an error with the number 40001.",
     "Each payment read an account that the other one changed. So no order of the two fits.",
     "So payment two begins again. Now it reads sixty. Minus forty is twenty: not allowed.")
step("What each level lets through",
     "A table with four rows and three columns, and each cell comes at its word. Head: “Read Committed”, “Repeatable Read”, “Serializable”. Row “sees changes before COMMIT”: no, no, no, all green. Row “a later query sees something new”: yes, yellow; no; no. Row “a lost change”: yes, red; error 40001; error 40001. Row “two payments break a rule together”: yes, red; yes, red; error 40001. A small label “PostgreSQL 18, measured”. Last, a second database with the MySQL logo and the same sign “Repeatable Read”; its row takes the 40 over the 70 with no error; a small label “from the tests of Hermitage”.",
     "Grace writes a table of her tests.",
     "No level shows a change before its COMMIT.",
     "At Read Committed, a later query can see new values and new rows. At the two others, it cannot.",
     "Read Committed also loses a change. The two others refuse the late program with 40001.",
     "Two payments that break a rule together? Only Serializable refuses one of them.",
     "This is PostgreSQL. Other databases mean something else with the same names.",
     "In MySQL, Repeatable Read lets a lost change through, with no error.")
step("Refused, so try again",
     "The editor with the loop, and each line lights up at its word: for (number in 1..5), work(), db.commit(), rollback(), if 40001, Thread.sleep(random). An arrow goes from the error back to BEGIN; a second, red arrow goes only to the last line, with a cross. Then a dice at the wait: 3 ms, 17 ms. Then try five with a stop sign: “Sorry, not done. Nothing was taken.” and a line in the log of the team. Then the console “test on a laptop”: 1,000 customers, 8 programs: 8,000 transactions; refused one time or more: R1; not done: 0. Then 10 customers: refused R2, not done: G2, yellow.",
     "The error 40001 is no fault in your program. It says: nothing was saved, please try again.",
     "So Grace writes a loop. It begins again from BEGIN, because all its numbers are old.",
     "Before each new try, it waits for some random milliseconds. So two programs meet less often.",
     "After five tries, it stops. Ivy reads: not done, nothing was taken. And the team gets a message.",
     "In a test with a thousand customers, at most R1W of one hundred are refused.",
     "With only ten customers, about one of four is refused, and some fail all five times.")
step("The bank was called two times",
     "The code of a card payment in the editor: BEGIN, add up, “call the bank: send 20 dollars to the shop”, main - 20, COMMIT. The line with the call gets a yellow frame. Cards: main 50, savings 50. A bank building with a counter, “calls: 0, sent: 0”. Try one: a telephone line goes to the bank: calls 1, sent 20; then a payment with the phone of Ivy takes 20 from savings and commits: savings 30; 40001. Try two: the call goes again: calls 2, sent 40, red; main 30; COMMIT. The arrow of the database turns the change of try one back; the telephone line to the bank has no way back. The real line: call inside: 2 tries, the bank got 2 calls and sent 40 dollars, and the main account of Ivy paid 20.",
     "But the loop has a trap. Ivy pays twenty dollars in a shop, from main.",
     "The program adds up both accounts for the rule. Then it calls the bank, before COMMIT.",
     "At the same moment, she pays twenty dollars from her savings with her phone.",
     "On try one, the program calls the bank. Then the database refuses, because the savings changed.",
     "On try two, it calls the bank again, and then COMMIT works.",
     "A small test bank counts: two calls, and forty dollars, for one payment of twenty.",
     "The database can take back a change, but not a call.")
step("The call comes after COMMIT",
     "The same code, and the line with the call moves down, below COMMIT. A red flash between COMMIT and the call: the shop waits with an empty hand. Then a new line comes into the transaction: INSERT INTO orders: 7001, 20 dollars, sent: false. The bracket of the transaction holds both: main - 20 and the order. After COMMIT: a small worker reads the open order, calls the bank with the card “7001”, the answer gets lost; it calls again with the same 7001; the bank looks into its book: “7001: known”, green; the order gets “sent: true”. The real line: call after: 2 tries, the bank got 2 calls and sent 20 dollars, and the main account of Ivy paid 20.",
     "So the call must come after COMMIT. But if the program dies between them, the shop gets no money.",
     "So the transaction also writes an order into a table: number 7001, twenty dollars, not sent.",
     "The payment and its order are saved together, or none of them.",
     "After COMMIT, a program reads the open orders, calls the bank, and then writes: sent.",
     "If the answer gets lost, it calls again with the same number.",
     "The bank knows this number, and pays one time. In the test: two calls, and twenty dollars.")
step("All parts in one picture",
     "One map. In the middle the database with the two accounts of Ivy, and the log below it. On the left the report, with its level “Repeatable Read” and one photo pinned to it, and lines to the accounts. On the right a payment of Ivy, with its level “Serializable”, a bracket with BEGIN, two changes and COMMIT, and a round arrow “40001: again from BEGIN, five times at most”. From COMMIT a line goes into the log. Far on the right the bank; a line goes there only from the table “orders” behind COMMIT, with the card 7001. Each part lights up at its word.",
     "The report begins a transaction at Repeatable Read. It reads all accounts from one snapshot.",
     "A payment begins at Serializable. Before COMMIT, nobody sees its changes.",
     "COMMIT writes one line into the log. Now all changes of the payment count.",
     "If the database refuses it, the loop starts again from BEGIN.",
     "And only after COMMIT, the order goes to the bank, with its number.")
step("When the normal level is enough",
     "Four cards in two rows; the first two with a green sign “Read Committed is enough”. Card 1: SELECT sum(balance) FROM accounts, one camera, one flash; the real test: 2,000 sums while four programs move money, all right. Card 2: UPDATE ... SET balance = balance - 10: the calculation stands inside the database, and two programs wait for each other at the row. Card 3, blue, “Repeatable Read”: many queries and one photo. Card 4, violet, “Serializable”: the rule “50 or more” over two rows.",
     "Often, the normal level is enough. One query for the sum is right, because it has one snapshot.",
     "One change is safe too, if the database calculates: balance minus ten, in the UPDATE itself.",
     "Take Repeatable Read for many queries that must fit together. It never refuses a report.",
     "Take Serializable for a rule over more than one row, and write the loop with it.")
step("Dos and don’ts",
     "Two cards: Do with three rows, and Do not with three rows.",
     "Do put changes that belong together into one transaction, because a program can die between them.",
     "Do give a report with many queries one snapshot, because others work while it reads.",
     "Do begin a refused transaction again from BEGIN, because its numbers are old.",
     "Do not call a bank or send a mail inside a transaction, because a new try does it again.",
     "Do not leave a transaction open while a person thinks, because old versions of rows stay.",
     "Do not trust the name of a level alone, because each database has its own rules.")
step("The old nights",
     "A shelf with old reports, some with a red mark. Then a list “bookings”: first, grey, the lines of the first day: Ivy, main, 50 and Ivy, savings, 50. Then transfer 311 (an example, the same as on the page), two lines: savings - 20 and main + 20, with the time; a bracket “in the same transaction”. The console “test”: the real answer: transfers NTRANS, not_zero 0; then accounts 2000, not_equal 0; green. Then a time line with the mark 02:00: all bookings on its left go into a sum: 100,000; the real answer: old_reports 110, wrong_before NWRONG, wrong_after 0. Then one report with 99,980: customer GAPC, GAPTEXT. Last, a new pile of reports with the sign “corrected” goes to the office.",
     "But who repairs the reports of the old nights?",
     "At Fernpay, each transfer also writes two bookings, minus twenty and plus twenty, with the time.",
     "They are in the same transaction.",
     "Each transfer makes zero, and each balance is the sum of its bookings. No money was ever lost.",
     "The first fifty dollars of each account are bookings too, from the first day.",
     "So she adds up all bookings before two o’clock, for each old night.",
     "Each sum is one hundred thousand. So she prints the wrong reports again, and tells the office why.")
step("The next night",
     "The desk of step 1, Grace calm now. Her screen: “night report, 02:00, all accounts: 100,000 dollars”, green, and below it “planned transfers: done”. Behind the scene again: the two rooms in one photo with a green frame; ten boxes. The cards of Ivy: main 70, savings 30, green. Your turn: a white sheet with one line, “a report or an export, and its level?”, and below it BEGIN ISOLATION LEVEL REPEATABLE READ;.",
     "It is two o’clock again. The planned transfers run, and the report reads.",
     "The sum is one hundred thousand dollars, the same as at the bank.",
     "Now it is your turn. Look for a report or an export that reads with more than one query.",
     "Which level does it have? If nobody knows, it has the normal one.",
     "In PostgreSQL, put these queries into one transaction at Repeatable Read.",
     "Then all its numbers come from the same moment.")

import re
LOG = lambda n: (ROOT / "brief/runs/txn-01" / f"{n}.log").read_text()
for n in ("film", "nights", "refused", "extra"): assert LOG(n).rstrip().endswith(f"== end of {n}.sh"), n
nights = LOG("nights"); hundred = nights[nights.index("== 2 "):]
wrong, low, high = re.search(r"Read Committed +wrong +(\d+) of 100: (\d+) too low, (\d+) too high", hundred).groups()
assert re.search(r"Repeatable Read +wrong +0 of 100", hundred)
def words(n):
    a = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(); b = "x x twenty thirty forty fifty sixty seventy eighty ninety".split()
    n = int(n); return a[n] if n < 20 else b[n // 10] + ("-" + a[n % 10] if n % 10 else "")
load = re.findall(r"^([\d,]+) customers, 8 programs: 8,000 transactions.*?or more: ([\d,]+)\n.*?not done: ([\d,]+)", LOG("refused"), re.M)
num = lambda x: int(x.replace(",", "")); many = [num(r) for c, r, _ in load if c == "1,000"]; few = [num(r) for c, r, _ in load if c == "10"]
share = lambda L: words(round(sum(L) / len(L) / 80))
ntrans = re.search(r"transfers \| not_zero.*?\n[-+]+\n +(\d+) \| +0 \| +0", nights).group(1)
gap = [None, *re.findall(r"^ +\d+ \| +(99980) \| +(\d+) \| (\w+) +\| +(\d+) \| +(\d+) \| +-20$", nights, re.M)[-1]]      # the last one: a night with only one customer behind the gap
VAL = {"NWRONGW": words(wrong), "NLOWW": words(low), "NHIGHW": words(high), "NWRONG": wrong, "NLOW": low, "NHIGH": high, "R1W": share([max(many)]), "R2W": share(few), "NTRANS": ntrans,
       "R1": load[0][1], "R2": load[1][1], "G2": load[1][2], "GAPC": gap[2], "GAPTEXT": f"{gap[3]}: {gap[4]} in the report, {gap[5]} at two o’clock"}
print(VAL, many, few, [g for c, _, g in load])
def put(x):
    for a, v in VAL.items(): x = re.sub(rf"\b{a}\b", v, x)
    return x
for s in S: s["picture"] = put(s["picture"]); s["lines"] = [put(l) for l in s["lines"]]

story = {
 "slug": "txn-01", "lesson": "txn-01", "title": "Transactions and their levels", "style": 2,
 "claim": "A transaction makes many steps count as one, and its level decides what it sees from the work of others.",
 "idea": "A report reads one account after the other, and planned transfers move money at the same time. So on many nights, its sum is wrong, and each morning it is right. Two rooms with boxes show one time, in steps 6 and 7, why: two counts at two moments, and then one photo. Grace first plays a transfer by hand and sees why it must be one transaction (both changes, or none): the planned transfers of Fernpay are like this already. Then she gives the report one snapshot for all its queries. Then she looks at the four promises of a transaction, at two programs that write one number, and at two payments that together break a rule. The strongest level refuses one of them, so the program needs a loop, and the call to the bank must come after COMMIT. In the end, she proves from the bookings that no money was ever lost.",
 "map": [["The accounts", "The boxes in two rooms"], ["A report that reads one account after the other", "A person who walks from room to room"], ["A transfer", "The helper who carries boxes to another room"], ["A snapshot", "A photo of both rooms"]],
 "limits": [
  "A photo is only for your eyes. A transaction can also change rows, and then the database must sometimes refuse it. Steps 17 to 21 show it.",
  "Fernpay, Ivy, the thousand customers, all amounts and the planned transfers are an example. In the test, each account begins with fifty dollars. In a real app, the balances are different, and customers also bring money in. Then the report compares its sum with the money at the bank at two o'clock.",
  f"The report of the test reads one account each two milliseconds, as with a network and a printed page: 2,000 x 2 ms = 4 s. The transfers come by chance, one each two seconds in the middle, from 5 to 30 dollars, in both directions. Then {wrong} of 100 nights were wrong, {low} too low and {high} too high.",
  "So about one night of three is right by luck. With more transfers, more nights are wrong.",
  "Why does the report not read all accounts in one query? It can, and this is also a cure: one query has one snapshot. But it must then keep all rows in its memory, or read them in portions from one open query. And this report also asks for the bookings of each account. The page shows this way too.",
  "A start of the report at another time is no cure. Customers also move money by hand, at any time of the day. Then the sum is wrong less often, and the fault is harder to find.",
  "In step 8, the program was killed with kill -9 between the two changes. In steps 10 and 16, the container of the database was killed (docker kill). A loss of power was not tested.",
  "In step 10, the changed row was on the disk already when the database died. It still does not count, because the log has no COMMIT for it.",
  "In step 13, the snapshot comes with the first query. So a transfer between BEGIN and this query is in the snapshot with both its changes, and the sum is right.",
  "The table of step 20 is measured with PostgreSQL 18.7. PostgreSQL also knows the name Read Uncommitted, and it works like Read Committed. The line about MySQL is from Hermitage, a set of tests for many databases, and its manual explains it: an UPDATE there also works on rows that changed after the snapshot. It was not measured here.",
  "The numbers of step 21 are from three tests with eight programs on one Mac. Each transaction reads, works for two milliseconds, and writes. Some refusals are false alarms: Serializable sometimes refuses a transaction that does no harm.",
  "In step 23, the program that reads the open orders runs again and again. So it also finds an order when the first program died after COMMIT. Two such programs can also read the same open order and both call. The bank must know the number of an order for both cases. If a bank has no such number, ask it first if the payment is there.",
  "In step 25, the lock and the change in the UPDATE itself are topics of the video about lost changes.",
  "In step 27, the time of a booking is the moment at which its transaction began. Both bookings of a transfer have the same time, so each old sum counts both or none."],
 "poster": "1.9",
 "say": {"Serializable": "serialyzable", "Each payment read an": "Each payment red an", "PostgreSQL": "post gress", "Fernpay": "Fern pay", "MySQL": "my sequel", "SQL": "sequel", "ACID": "acid", "UPDATE": "update", "40001": "forty thousand one", "7001": "seven thousand one",
         "99,955": "ninety-nine thousand, nine hundred and fifty-five", "99,970": "ninety-nine thousand, nine hundred and seventy", "100,010": "one hundred thousand and ten"}, "fine": [],
 "view": {"open": [1], "analogy": [6, 7], "back": [2, 3, 28], "job": [3, 4, 5, 8, 9, 12, 13, 14, 17, 21, 22, 27], "where": [20, 24], "when": [25], "dos": [26],
  "hard": {"why the sum is wrong": [3, 4, 5], "all or nothing": [8, 9, 10], "nobody sees half a transfer": [11], "one snapshot for each query, or for all": [12, 13, 14], "the four promises": [15, 16], "two writers": [17], "a rule over two rows": [18, 19], "what each level lets through": [20], "try again, safely": [21, 22, 23], "the old reports": [27]}},
 "steps": S}
F = ROOT / "videos/films/txn-01"
F.mkdir(parents=True, exist_ok=True)
(F / "story.json").write_text(json.dumps(story, ensure_ascii=False, indent=1) + "\n")
(F / "commands.txt").write_text("""SELECT balance FROM ivy WHERE name = 'main';

BEGIN;
UPDATE ivy SET balance = balance - 20 WHERE name = 'savings';
UPDATE ivy SET balance = balance + 20 WHERE name = 'main';
COMMIT;

BEGIN ISOLATION LEVEL REPEATABLE READ;

BEGIN ISOLATION LEVEL SERIALIZABLE;

SELECT sum(balance) FROM ivy;
""")
print(len(S), "steps,", sum(len(l.split()) for s in S for l in s["lines"]), "words")
