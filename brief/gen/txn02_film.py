#!/usr/bin/env python3
"""The script of the film of txn-02, "Ten minus three minus two is eight". Run: python3 brief/gen/txn02_film.py
It writes videos/films/txn-02/story.json and commands.txt. Each output that the film shows is in brief/runs/txn-02: film.log (the work by hand with two or
three consoles), mysql.log (the same two sales in MySQL 8.4), load.log (1,000 sales with 20 programs, and the list of jobs) and repair.log (ten days with the
old program, and the repair of the wrong numbers) and limit.log (the same sales with at most five tries)."""
import json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[2]
S = []
def step(title, picture, *lines, **k): S.append({"title": title, "picture": picture, **k, "lines": list(lines)})

step("Ten minus three minus two is eight",
     "Oskar in his greenhouse with his phone, the tables with pots behind him. His screen: “Greenleaf, rose: 8 left”, red, and beside him a customer with a speech bubble “6?”; the phone answers “yes, 8 left”. Behind the scene: one blackboard. Two hands with two pieces of chalk write at the same place, and a red 8 stands over a pale 7. Expected: “5 roses”. Wrong: “8 roses”. At the last sentence: one hand writes “- 3”, the other hand waits and then writes “- 2”, and a green 5 stands below.",
     "Oskar has ten rose plants in his greenhouse.",
     "He sells three, and types it into his app. At the same time, Mila sells two, and types it too.",
     "So five are left. But the app says eight.",
     "Now a customer asks for six. The app says yes, but only five plants stand there.",
     "No error came, and both sales are saved.",
     "In this video, you stop a lost change, in four ways.",
     open={"problem": "Oskar has ten roses. Two sales at the same time take three and two. The app says eight, and then it says yes to a customer who wants six.",
           "topic": "Lost changes, and four ways to stop them", "promise": "You lose one of two changes on purpose. You stop it in four ways. And you let many workers share one list of jobs."})
step("Both sales are saved",
     "The name card of Olivia, “developer of Greenleaf, an app for plant shops”. Her console “greenleaf, the real database”. First the table sales with the real lines: Oskar, 3, opened 10:14:10, saved 10:16:10; Mila, 2, opened 10:14:40, saved 10:16:40; a green tick at both pieces. Then the table plants with the columns id, name, n; the row 7, rose, 8 lights up, and the 8 gets a red frame. Two small portraits, Oskar and Mila, at their lines. Last, a question mark at the 8, and a pen with no hand.",
     "Olivia is a developer. Her team makes this app, Greenleaf.",
     "She opens a console, a window for commands to the database.",
     "Both sales are there: Oskar sold three roses, and Mila, his helper, sold two.",
     "In the table of the plants, each kind of plant has one row.",
     "The row of the rose says how many are left: eight.",
     "So the sales are right, and the number is wrong. Who writes this number?")
step("The page calculates",
     "The code of the page on the left, and two phones on the right, one above the other: “Oskar” and “Mila”. Between them and the row of the rose (10) stands the server. Both phones load: 10 and 10. On the phone of Oskar: “sold: 3”, then 10 - 3 = 7. A letter goes to the server with two lines: “sold: 3” and “new number: 7”; the server puts the 3 into the table sales and the 7 into the row, with UPDATE plants SET n = 7 WHERE id = 7. The phone of Mila still shows 10, in yellow. Then 10 - 2 = 8, her letter “sold: 2, new number: 8”, and a red 8 goes over the 7.",
     "She opens the code. The page of a plant loads its number: ten.",
     "Oskar types: three sold. The page calculates ten minus three: seven.",
     "He saves. The page sends to the server: three sold, new number seven.",
     "The server saves the sale. Then it changes the row of the rose to seven, with an UPDATE.",
     "But Mila opened her page before he saved. Her page still says ten.",
     "It sends ten minus two: eight. And the eight goes over the seven.")
step("Two minutes",
     "Two bars on one time line, both with the two marks “open” and “save”: a program, a bar as thin as a hair, “some milliseconds”; a person with a telephone, a long bar, “2 minutes”. Then a line of 20 minutes with one sale in it, and the bar of 2 minutes on it: one tenth gets yellow. Last, the test of the team as two bars, one behind the other with a gap, with a green tick and a grey cloud “and at the same time?”.",
     "How much time is between the look and the save?",
     "In a program, milliseconds. But a person talks to a customer for two minutes.",
     "Take a plant that sells well: one sale each twenty minutes.",
     "Two minutes are a tenth of twenty minutes. So about one of ten sales meets another one.",
     "The test of the team sold one after the other. So it never saw this.")
step("Two consoles, one number",
     "Two consoles side by side, both “test”: left “first console: the page of Oskar”, right “second console: the page of Mila”. Above them the row of the rose as one large card: 10. Typed on the left: SELECT n FROM plants WHERE id = 7; 10. The same on the right: 10. Above each console a small thought card “10”. Left: UPDATE plants SET n = 7 WHERE id = 7; UPDATE 1; the card 7. Right: UPDATE plants SET n = 8 WHERE id = 7; UPDATE 1; the card 8, red; three small roses fall off the card. A paper: 10 - 3 - 2 = 5, green. Last, the name “lost change”, and small below it “lost update”.",
     "Olivia plays it slowly, on a test database.",
     "The first console is the page of Oskar, and the second console is the page of Mila.",
     "Both ask for the number of the rose, and both get ten.",
     "The first console writes seven. The second console writes eight.",
     "Five is right, but the row says eight. So the sale of three is missing in the number.",
     "This is a lost change: two programs look at one number, and the last write wins.")
step("Two cashiers, one paper",
     "A small theatre with two counters, soft 3D: Anna on the left, Ben on the right, one paper between them: “free seats: 50”. Both look at the paper, and both get a thought cloud “50”. Anna gives a ticket to a visitor, and writes 49 on the paper. Ben gives a ticket to a visitor; his cloud still says 50; he writes 49 over the 49. Two visitors go to two seats. The paper with 49, red, beside the hall with two taken seats: 50 - 2 = 48. Last, the evening: the hall is full, and one visitor stands at the door with a ticket.",
     "Think of a small theatre with two cashiers, Anna and Ben. They share one paper.",
     "On it stands how many seats are free: fifty. Anna looks: fifty. Ben looks: fifty.",
     "Anna sells a ticket, and writes forty-nine.",
     "Ben sells a ticket too. In his head is still fifty, so he also writes forty-nine.",
     "Two tickets are sold, but the paper went down by only one. So one visitor gets no seat.",
     "Both calculated right. But the fifty in the head of Ben was old.")
step("Four ways at the counter",
     "The same counter, and four small scenes that come one after the other, each with its big number 1 to 4. 1: the paper has lines “- 1” and “- 1”, no other number is written. 2: Anna holds the paper in her hand, Ben stands beside her with empty hands. 3: Ben holds the pen over the paper and compares: “50?” with the 49 on it; he turns back. 4: a third person with a cap stands behind the counter and holds the arm of Ben. Last, the four scenes stand in one row; then Anna with the paper alone, and beside it two consoles that do not see each other.",
     "How can they stop this? They know four ways, and a database has all four.",
     "One: nobody writes a new number. They write only: minus one.",
     "Two: Anna takes the paper into her hand before she looks. Ben must wait until she puts it back.",
     "Three: Ben writes only if the paper still says fifty. If not, he begins again.",
     "Four: a third person watches the paper, and stops Ben when his fifty is old.",
     "But Ben sees the paper in her hand. A program sees nothing. It must ask for it.")
step("The lock comes too late",
     "The two consoles and the card of the rose: 10. Typed: BEGIN; on both sides; both read 10. Left: UPDATE plants SET n = 7; a lock closes on the card, in the colour of the left console, and a pencil 7 stands beside the 10. Right: UPDATE plants SET n = 8: no answer, an hourglass. Left: COMMIT; the 7 gets ink, the lock opens; at once it closes in the colour of the right console, and the 8 comes: UPDATE 1; COMMIT; 8, red. Then a time line of the right console: “look: 10”, “calculate: 8”, “lock”, “write: 8”; the lock stands behind the first two, with a red arrow to the place before “look”.",
     "Does a database not have locks? A lock says: one may change this row, and the others wait.",
     "PostgreSQL does this by itself. Each UPDATE locks its row up to the end of its transaction.",
     "A transaction is a group of commands that belong together. COMMIT ends it, and saves it.",
     "The rose has ten again. Both consoles begin a transaction, and both look: ten.",
     "The first console writes seven. The second console wants to write eight, and now it waits.",
     "After the COMMIT of the first console, it goes on. It writes: eight!",
     "So the lock works, but it comes too late. The eight was ready before it.")
step("Way one: the database calculates",
     "The scene 1 of the counter, small, in the corner. In the editor two lines: SET n = 7 gets grey, and SET n = n - 3 comes below it. The two consoles, the card 10. Left: BEGIN; UPDATE plants SET n = n - 3 WHERE id = 7; pencil 7, lock. Right: BEGIN; UPDATE plants SET n = n - 2 WHERE id = 7; hourglass. Left: COMMIT; 7. Right goes on: UPDATE 1; the card 5, green. No thought cards stand above the consoles now. Last, the letter of the page, “sold: 3, new number: 7”; the server crosses the line with the 7 out and takes the 3.",
     "Way one was: write only minus one. In the database, this is one line.",
     "The rose has ten again. The first console takes three away, with no COMMIT yet.",
     "The second console takes two away, and waits.",
     "After the COMMIT it goes on, and now the rose has five!",
     "The page can stay as it is. The server now uses only the three, and not the seven.")
step("Why it takes the seven",
     "The card of the rose as a small pile: on top the new row 7 in pencil, below it the saved row 10. The second console has a photo “10” from its SELECT, the real output: 10. Then it sends n - 2 and waits at the lock. Left: COMMIT; the 7 gets ink. A hand of the second console reaches first to the photo, a red cross, and then to the card: 7. Below it the sum: 7 - 2 = 5, green, and the real answer of the same UPDATE with RETURNING n: 5. Last, a dial “level” at “Read Committed, the normal one”.",
     "But a command reads from a snapshot: all rows as they are saved at one moment.",
     "While the first console is not ready, the second console looks: still ten.",
     "So why does its UPDATE calculate with seven?",
     "Because an UPDATE must not build on an old row. After the wait, it takes the newest saved one.",
     "Seven minus two is five.",
     "A level says how much a transaction sees from others. This is Read Committed, the normal one.")
step("Not below zero",
     "The card of the rose: 5, and a customer with a paper “6, please”: 5 - 6 = -1, red. Typed: UPDATE plants SET n = n - 6 WHERE id = 7 AND n >= 6; the last part turns blue; the real answer: UPDATE 0, in a yellow frame. Then a fork behind it: “0” goes to the phone of the customer: “only 5 are left”, and “1” goes to a bracket with two things in it: the UPDATE and a new row in the table sales. Last, two customers, “3, please” and “3, please”, and the two consoles: left UPDATE 1, right an hourglass, then UPDATE 0; the card 2.",
     "Five roses are left, and a customer wants six.",
     "So the UPDATE gets a condition: only if the number is six or more.",
     "The answer is: UPDATE zero. No row was changed. But this is no error!",
     "So the program must look at the zero. If not, it sells plants that are not there.",
     "With zero, the customer sees: only five are left.",
     "With one, the program saves the sale in the same transaction. So both count, or none.",
     "And if two customers want three each, at the same moment?",
     "One gets three. The other one waits, and gets zero.")
step("Way two: lock the row first",
     "The scene 2 of the counter in the corner: Anna holds the paper. A price sign: “8 roses or more: 9 dollars each. Fewer: 10 dollars each”, and the code of the server with this rule. Then the two consoles, the card 10. Left: BEGIN; typed: SELECT n FROM plants WHERE id = 7 FOR UPDATE; 10; the lock closes now, at the look. A bill: 3 x 9 = 27. Right: the same line, an hourglass. Left: UPDATE n = 7; COMMIT. Right: 7; 7 is fewer than 8; a bill: 2 x 10 = 20; UPDATE n = 5; COMMIT; the card 5, green. The time line of step 8 again, small: now the lock stands before all other marks.",
     "Sometimes the program needs the number for its own calculation.",
     "Oskar has a price rule: with eight roses or more, each one costs nine dollars. With fewer, ten.",
     "This rule is in the program. So it must read the number first, and then calculate.",
     "So it takes the paper into its hand. SELECT with FOR UPDATE reads the row, and locks it.",
     "The rose has ten again. The first console gets ten, and the lock. Three cost twenty-seven.",
     "The second console asks in the same way, and waits. The first one writes seven, and commits.",
     "Now the second one gets seven. Seven is fewer than eight, so two cost twenty. Five are left.")
step("Who waits, and who does not",
     "The card of the rose with the lock of the first console. Four programs come, one at each sentence. “UPDATE rose” and “SELECT ... FOR UPDATE” stand before the lock with an hourglass. “SELECT n” goes past the lock, and comes back with 10, green: “the page of a customer”. “UPDATE rose, market” goes to another card with its own lock, and is ready. Then a fifth one, an old program: it looked before with no lock, cloud 10; it waits at its UPDATE and then writes a red 8. Last, a clock beside the lock: a short green piece “some milliseconds”, and a person with a cup of tea, red, “not here”.",
     "Ten roses again, and the first console has the lock. Who waits? Each program that needs it too.",
     "A plain SELECT does not wait. Who only opens the page sees ten at once.",
     "Each other plant has its own lock.",
     "But one old program breaks it. It looks with no lock, waits at its UPDATE, and writes eight.",
     "So each program that changes the number must use one of the four ways.",
     "And be quick, because all other sales of the rose wait.")
step("Way three: a version",
     "The scene 3 of the counter in the corner. Oskar at a table, he counts pots by hand; his phone with the page “rose”: fields “number”, “text”, “price”; a clock: 5 minutes. Then the row of the rose gets a new column: version 1. A small sale “- 1” goes by in grey, and the version goes to 2, as an example; then the row stands at 10 and version 1. The two consoles: both SELECT n, version: 10, 1. Left: UPDATE plants SET n = 7, version = 2 WHERE id = 7 AND version = 1; UPDATE 1; the card 7, version 2. Right: UPDATE plants SET n = 8, version = 2 WHERE id = 7 AND version = 1; the “1” and the “2” of the card are compared, not equal; UPDATE 0, yellow; the card stays 7.",
     "But some pages have no minus. Oskar counts the roses by hand, and types how many he found.",
     "Such a page is open for minutes, and no lock may stay so long.",
     "So each row gets one more column, its version. Each change makes it one higher, also a sale.",
     "We show it with the same two sales. The rose has ten again, version one, and both consoles see it.",
     "The first console writes seven and version two, but only if the version is still one.",
     "The second console does the same with eight. But the version is two now. Zero rows!",
     "The check and the write are one command. So nobody comes between them.")
step("Zero rows: ask the person",
     "The right console: UPDATE 0, and an arrow to a new SELECT n, version: 7, 2. Then the phone of Mila, large: “Somebody saved before you. You saw: 10. Now: 7. You sold: 2.” and two buttons “save 5” and “stop”. She presses “save 5”; the console: UPDATE plants SET n = 5, version = 3 WHERE id = 7 AND version = 2; UPDATE 1; the card 5, version 3, green. Then a second phone beside it, grey: “saved!”, with a red cross, and the 2 roses fall through the floor: the program that does not look at the zero.",
     "What does the program do with the zero? First, it looks at the row again: seven, version two.",
     "Then the page of Mila shows both numbers: you saw ten, and now it is seven.",
     "She sold two. So she saves five, if the version is still two. It is.",
     "Why ask? Minus two is easy for a program. But after a count by hand, only a person can decide.",
     "A program that does not look at the zero says: saved. Then a change is lost again.")
step("Way four: the database refuses",
     "The scene 4 of the counter in the corner: the person with the cap. A dial “level” goes from “Read Committed” to “Repeatable Read”. The two consoles, the card 10: BEGIN ISOLATION LEVEL REPEATABLE READ; on both sides; each has a photo “10” pinned above it. Left: n = 7, a pencil number. Right: n = 8; an hourglass. Left: COMMIT; 7 in ink. Then on the right the real line ERROR: could not serialize access due to concurrent update, and 40001 in a yellow frame; the card stays 7. An arrow goes back to BEGIN with “try 2 of 5”; a new photo “7”; 7 - 2 = 5; UPDATE 1; COMMIT; the card 5, green.",
     "Way four was the person who watches. The database does this at a stronger level.",
     "At Repeatable Read, all commands of a transaction see one snapshot.",
     "The rose has ten again, and both consoles see it. The first console writes seven.",
     "The second console wants to write eight, and waits. After the COMMIT, it gets an error: 40001.",
     "It means: this row changed after your snapshot, and nothing was saved.",
     "So each program needs a loop: begin again, at most five times. Now it gets seven, and writes five.")
step("The same name in MySQL",
     "Two consoles with the logo of MySQL, and the same sign “Repeatable Read, the normal level here”. The card 10. Both: START TRANSACTION; SELECT: 10. Left: n = 7, a pencil number. Right: n = 8; an hourglass. Left: COMMIT; 7 in ink. Then on the right the real line: Query OK, 1 row affected; COMMIT; the card 8, red. Beside it, small, the last picture of step 16 with PostgreSQL: 40001, and then 5. Last, two lines with a green tick below the logo: “SET n = n - 2” and “FOR UPDATE”, both with a 5.",
     "Is this the same in each database? She tries MySQL.",
     "Its normal level has the same name, Repeatable Read.",
     "The rose has ten there too, and both consoles see it. The first console writes seven.",
     "The second console waits. After the COMMIT, it writes eight: no error, and the three are lost.",
     "So do not trust the name of a level. Try it.",
     "Way one and way two work in MySQL too.")
step("One thousand sales, twenty programs",
     "The console “test on a laptop”. Twenty small programs stand round one card, all with the cloud “1,000”; twenty pens, and only one “999” stays: “20 sales, and the number goes down by 1”. Then the real lines of load.log, each at its word: no cure: lost 944, 950, 949, red. Four rows: lost 0, 0, 0, 0, green. Then bars for the time, first run: 0.6 s, 4.6 s, 4.4 s, 4.5 s, and at the two last ones a small counter “tries: 3,247 and 3,223”. Then the two bars again with a stop sign “5 tries”: “not done: 411 and 420”, yellow. Last, two hundred cards in place of one, and the twenty programs rarely meet: all bars are below 1 s.",
     "Now one thousand sales of one plant, with twenty programs at once.",
     "With no cure, about nine hundred and fifty are lost.",
     "Twenty programs see the same number, and only one write stays. So nineteen of twenty are lost.",
     "With each of the four ways, no sale is lost.",
     "The database alone needs half a second. With the lock, over four: it stays while a program works.",
     "The version and the stronger level need over four too, and more than three thousand tries.",
     "Here, a refused sale tries again with no limit. With five tries, four of ten are not done.",
     "With two hundred plants, the sales rarely meet. Then each way needs less than a second.")
step("Which way, and when",
     "A table with four rows and three columns, and each row comes at its word; head: “when”, “what waits”, “the program must”. Row 1, “n = n - 3”: “plus or minus”; “the others, very short”; “look at UPDATE 0”. Row 2, “FOR UPDATE”: “the program calculates”; “the others, as long as you hold it”; “be quick”. Row 3, “version”: “a person has the page open”; “nobody at the look”; “look at 0 rows, and ask”. Row 4, “Repeatable Read”: “you need one snapshot anyway”; “the other writer”; “catch 40001, and begin again”. Row 1 has a green star “first choice”.",
     "Which way do you take? For plus and minus, let the database calculate. It is the quickest way.",
     "Does your program need the number first? Lock the row, and then read it.",
     "Is a person in between? Take a version, and show both numbers.",
     "Does your transaction need one snapshot anyway? Then take the stronger level, with the loop.")
step("Three workers, one job",
     "A sale goes over the counter, and a card “send bill 1” falls into a table jobs with the columns id, what, state; six rows, all “open”. Three workers stand beside it, first, second, third. Each sends the same line: SELECT id FROM jobs WHERE state = 'open' ORDER BY id LIMIT 1; all three hands reach to row 1. Three letters “bill 1” go to the customer of bill 1, red, and three letters “bill 2” to the next one. The real line: plain SELECT, 6.1 s, 18 mails for 6 bills. Then FOR UPDATE at the end of the line: a lock on row 1; the first worker works, the two others have an hourglass; the real line: FOR UPDATE, 6.1 s, 6 mails.",
     "The same fault can hide in a list. For each sale, Greenleaf sends a bill by mail.",
     "Each bill is a job: one row with the state open. A worker is a program for jobs.",
     "It looks for the first open job, does it, and writes: done.",
     "Six jobs are open, and three workers start. All three find the same one.",
     "So each customer gets the same bill three times.",
     "With FOR UPDATE, each bill goes out one time. But only one worker works, and the others wait.",
     "So six jobs of one second take six seconds.")
step("Take the next free one",
     "The table jobs again, all six open. Typed: SELECT id FROM jobs WHERE state = 'open' ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED; the last two words turn blue. The first worker: a lock on row 1. The second worker jumps in a bow over row 1 and takes row 2. The third one jumps over both and takes row 3. All three work at the same time; then 4, 5, 6. Three bars: 6.1 s, 6.1 s, 2.0 s, the last one green, “6 mails”. Then a red flash at the first worker with a new job table: its cable breaks, its lock goes away, row 1 is still “open”, and a new worker takes it: the real line, 1, send bill 1.",
     "But why wait? Any open job is good.",
     "So the SELECT gets two more words: SKIP LOCKED. Jump over each row that somebody holds.",
     "The first worker takes job one. The second worker jumps over it, and takes job two.",
     "The third worker takes job three, and nobody waits. Six jobs take two seconds.",
     "And if a worker dies? Its transaction ends, and its lock is gone.",
     "The job is still open, so the next worker takes it.")
step("A job of ten minutes",
     "A worker holds the lock of job 1, and a clock runs: 10 minutes; a pile of old rows grows, and a broom waits before it: the real line, 10000 are dead but not yet removable. Then the row of job 1 gets two more columns: worker “first”, taken until “10:15”; COMMIT; the lock opens, and the worker goes away with its job. Then the clock passes 10:15 while the first worker still works, slowly; the third worker takes job 1 too. Two letters with the card “bill 1” go to the mail service; its book: “bill 1: known”; only one letter goes to the customer, green. Last, the first worker writes “done”: UPDATE 0.",
     "Here, a transaction stays open for the full job. For ten minutes, this is bad.",
     "It stops the clean-up of old rows.",
     "So the worker writes into the row: taken until a quarter past ten. It commits at once.",
     "Then it does the job. If it dies, this time goes by, and the next worker takes the job.",
     "But what if it was only slow? Then two workers do the same job.",
     "So each bill has a key: bill one. With this key, the mail service sends it only one time.",
     "And the slow worker gets zero rows at its end: the job is not its own any more.")
step("Each one waits for the other",
     "Two cards side by side: “7: rose, greenhouse” 10 and “8: rose, market” 10. Oskar carries 4 pots to the right, Mila carries 3 pots to the left. The two consoles: left UPDATE row 7: n - 4, its lock closes on card 7. Right UPDATE row 8: n - 3, its lock closes on card 8. Left: UPDATE row 8: n + 4, hourglass. Right: UPDATE row 7: n + 3, hourglass; two arrows make a circle, red. A clock: 1 second; the real line in the left console: ERROR: deadlock detected; its pencil numbers go away, the right one finishes: 13 and 7; then the left one again: 9 and 11. Then both cards at 10 again, and both consoles begin with card 7: the right one waits before card 7 and holds nothing; 9 and 11, green.",
     "Locks have one more trap. Oskar also sells at the market. Those ten roses have their own row.",
     "He carries four from the greenhouse to the market. At the same time, Mila brings three back.",
     "He holds the greenhouse row, and wants the market row. She holds the market row, and wants his.",
     "Each one waits for the other. This is a deadlock.",
     "After one second, PostgreSQL finds the circle, and ends one of them with an error.",
     "Its program begins again.",
     "Better: both change the rows in the same order, first the greenhouse, then the market.",
     "Now Mila waits at the greenhouse row, and holds nothing. Both get through.")
step("All parts in one picture",
     "One map. In the middle the table plants with the row of the rose and its lock, and the row of the market below it. On the left three pages: “sale”, with an arrow “- 3, only if n >= 3”; “price rule” on the server, with an arrow “FOR UPDATE” and back; “count by hand”, with an arrow “only if version = 1”. Below them a transaction with two rows, and the sign “first 7, then 8”. From the sale an arrow to the table jobs on the right; three workers take the rows 1, 2, 3, and a letter with a key goes to the mail service. At each arrow back a small answer: 1, 0, 40001. Each part lights up at its word.",
     "All parts in one picture. A sale sends minus three, and the database calculates.",
     "Zero rows means: not enough.",
     "The price rule locks the row first. Then it calculates, and writes.",
     "The count by hand sends the version that it read. Zero rows means: ask the person.",
     "Who needs two rows takes them in the same order.",
     "And each sale makes a job. Each worker takes the next free one.")
step("When you need no cure",
     "Four cards in two rows. 1: one program and one row, no other arrow: green. 2: a watering can and “last watered: 9:00”, two hands write 9:00 and 9:05, and 9:05 stays: green. 3: a counter “views: 41” with two lines: “program: 1.0 s, 950 lost” and “views = views + 1: 1.0 s, 0 lost”. 4: two tables, “came in” and “sold”, with no number beside them, and the sum below: 10 sales, 0.05 ms; 100,000 sales, 6 ms, yellow. Last, the table plants of Greenleaf with its number, and the table sales behind it, with a line between them.",
     "Do you always need a cure? No. If only one program writes, nobody comes between.",
     "Or if the new value does not come from the old one: watered at nine.",
     "One lost view harms nobody. But plus one in the UPDATE costs nothing more.",
     "Another way: store no number. The app adds up what came in, and takes away each sale.",
     "So no sale is lost, and ten sales are quick.",
     "One hundred thousand took six milliseconds, nearly two hundred times longer than one number.",
     "So Greenleaf keeps both: the sales, and the number for a quick look.")
step("Dos and don’ts",
     "Two cards: Do with three rows, and Do not with three rows.",
     "Do let the database calculate, because it takes the newest number.",
     "Do look at how many rows were changed, because zero is no error.",
     "Do repair each program that writes the number, because one old one is enough.",
     "Do not hold a lock while a person thinks, because all others wait.",
     "Do not trust a test with one seller, because this fault needs two.",
     "Do not lock two rows in different orders, because each one can wait for the other.")
step("The other wrong numbers",
     "The server of step 9, live now, with a green tick. Then the console “greenleaf, the real database”. The sum for the rose: came 10, sold 3 + 2 = 5, so 5 is right; the row says 8. Then the card of the rose: a hand wants to write 5, red cross, because a small sale “- 1” comes in this moment; then the hand writes “- 3”: 8 - 1 - 3 = 4, and the list says 4 too, green. Last, Oskar with a pencil between the pots; a broken pot lies on the floor; a new row “broken, 1” goes into the list, the number and the sum both go from 4 to 3, green.",
     "The new server is live. But the old wrong numbers are still there.",
     "How to find them? What came in, minus what was sold, must be the number.",
     "Ten roses came, and five were sold. So five is right, and the row says eight.",
     "Does she write five? No. Maybe somebody sells a rose at this moment.",
     "She writes minus three, and then this sale counts too.",
     "Then Oskar counts the real plants. A broken pot gets a row too, because the sum must see it.")
step("Ten minus three minus two is five",
     "The greenhouse of step 1, Oskar calm now. His phone: “Greenleaf, rose: 0 left”; then ten new roses stand on the table, and the phone says “10 left”. Behind the scene again: the blackboard with 10; one hand writes “- 3”, the other hand waits, then it writes “- 2”; a green 5. His phone: “5 left”, and five pots stand on the table. Your turn: a white sheet with three lines “get, calculate, save”, a magnifying glass over it, and below it UPDATE plants SET n = n - 3 WHERE id = 7 AND n >= 3;.",
     "These roses are sold. Some days later, ten new roses come, and Oskar sells three.",
     "At the same time, Mila sells two.",
     "The app says five. And five plants stand in the greenhouse.",
     "Now it is your turn. Look in your code for a number that a program loads, changes and saves.",
     "Can two people do this at once? Then put the plus or the minus into the UPDATE.",
     "And look at the answer: one row, or zero.")

LOG = lambda n: (ROOT / "brief/runs/txn-02" / f"{n}.log").read_text()
for n in ("film", "mysql", "load", "repair", "limit"): assert LOG(n).rstrip().endswith(f"== end of {n}.sh"), n
load = LOG("load"); one = load[load.index("== 1 "):load.index("== 2 ")]; many = load[load.index("== 2 "):load.index("== 3 ")]
val = lambda text, way: [tuple(float(x.replace(",", "")) for x in m) for m in re.findall(rf"^{way} +taken +[\d,]+ +lost +([\d,]+) +tries +([\d,]+) .*?(\d+) +([\d.]+) s$", text, re.M)]
assert [x[0] for x in val(one, "no cure")] == [944, 950, 949] and all(x[0] == 0 for w in ("database calculates", "lock at the read", "version", "Repeatable Read") for x in val(one, w) + val(many, w))
assert [val(one, w)[0][3] for w in ("database calculates", "lock at the read", "version", "Repeatable Read")] == [0.6, 4.6, 4.4, 4.5] and (val(one, "version")[0][1], val(one, "Repeatable Read")[0][1]) == (3247, 3223)
assert all(4 < x[3] < 5 for w in ("lock at the read", "version", "Repeatable Read") for x in val(one, w)) and all(x[3] < 1 for w in ("no cure", "version", "Repeatable Read") for x in val(many, w))
nd = [int(x) for x in re.findall(r"^(?:version|Repeatable Read) .*not done (\d+)$", LOG("limit"), re.M)]; assert nd == [411, 420, 400, 414, 401, 423] + [0] * 6, nd
rep = LOG("repair"); assert re.search(r"7 \|  2033 \| +180 \| +8\.9", rep) and re.search(r" 200 \| +101 \| +0 \|", rep)

story = {
 "slug": "txn-02", "lesson": "txn-02", "title": "Lost changes, and four ways to stop them", "style": 2,
 "claim": "When two programs look at one number and each writes a new one, one change gets lost. So let the database calculate.",
 "idea": "Two sellers have the page of the same plant open. Each page calculates a new number from the ten that it saw, and the last save wins. Olivia plays it with two consoles and finds that the lock of the database works, but comes too late. Two cashiers with one paper show one time, in steps 6 and 7, the fault and all four ways. Then the same ten, minus three, minus two goes through the four ways: the database calculates, a lock before the look, a version, and a level that refuses. One thousand sales at the same time prove them, and a table says when to take which one. The same fault in a list of jobs needs SKIP LOCKED, and two rows need one order. In the end, she finds the other wrong numbers, and repairs them with the cure of this video: a difference, and not a full number.",
 "map": [["The row of the plant", "The paper"], ["The number that a program loaded", "The number in the head of Ben"], ["n = n - 1", "Only “minus one” on the paper"], ["A lock before the look", "Anna holds the paper in her hand"], ["A version", "Ben looks if the paper still says fifty"], ["The level Repeatable Read", "A third person who watches the paper"]],
 "limits": [
  "Ben sees that Anna holds the paper. A program sees nothing: it must ask for the lock. And with the third way, Ben can look and then write too late. In the database, look and write are one command.",
  "Greenleaf, Oskar, Mila, the prices and all amounts are an example. The form of the fault is real: a page loads a number, a person works, and the page sends the full new number.",
  "In step 1, the app sees eight, and says yes to six. Nobody types this sale, because only five plants stand there. So the row still says eight in steps 2 and 27.",
  "In step 4, one sale each twenty minutes and a page that is open for two minutes are an example. One of ten is the quick calculation. The test played ten days with sales by chance: for the plants with 270 to 330 sales in ten days, 180 of 2,033 sales had another save between their own look and their own save. That is 8.9 of 100. In a program, this time is some milliseconds, so the fault is rare there, but it does not go away.",
  "In step 5, each command is a transaction of its own, so nobody waits. In step 8, both consoles begin a transaction, so the wait is visible. The result is the same: eight.",
  "In step 9, an old page can stay in use, because the server uses only the three. If your page sends only the full number, the server cannot repair it: change the page too, and refuse the old one.",
  "Step 10 is true for Read Committed. After the wait, PostgreSQL also looks at the WHERE again, as step 11 shows.",
  "In step 11, the table also has the rule CHECK (n >= 0). It is a good second safety, but it gives an error, and the condition gives a clear zero.",
  "In step 12, such a small price rule also fits into SQL. It stands for a rule that is long, or that needs other data.",
  "In step 18, each program works for two milliseconds between look and write. The numbers are from three tests on one Mac with PostgreSQL 18.7 and two processors. A sale that was refused waits for some random milliseconds, and begins again until it is done. One sale needed 85 tries. With a limit of five tries, 400 to 423 of 1,000 sales were not done, and with 200 plants, all were done. So on one busy row, the first two ways are better.",
  "In step 20, a worker with the plain SELECT looks and works for one second, and all three start at the same time. In real life, they meet less often, and a customer sometimes gets two bills.",
  "In step 21, a worker that dies after the mail and before its COMMIT leaves the job open. So the mail goes out again. The key of step 22 helps here too.",
  "In step 22, the time must be longer than a normal job. A long job can also move its time forward while it runs. In the test, the time was two seconds and not fifteen minutes. The mail service was a table with a key.",
  "In step 23, the first console waited first, and it got the error. PostgreSQL does not promise which one it ends.",
  "In step 25, the views were counted with twenty programs and no work between look and write: 1.0, 0.9 and 0.8 s when the program calculates, and 1.0, 0.6 and 0.7 s when the database calculates. The sum of 100,000 rows read an index. With no number, the rule “not below zero” is a rule over many rows, and a later video shows this.",
  "In step 27, the sum is right only if each sale saves its row and its number in one transaction. In a test with ten days of the old program, 101 of 200 plants were wrong, and each number was too high, because only sales were lost. A lost delivery makes it too low. If a count by hand changes only the number, the next repair takes the count away. So each difference is a row too."],
 "poster": "1.9",
 "say": {"PostgreSQL": "post gress", "MySQL": "my sequel", "SQL": "sequel", "UPDATE": "update", "SELECT": "select", "FOR UPDATE": "for update", "SKIP LOCKED": "skip locked", "COMMIT": "commit", "BEGIN": "begin", "40001": "forty thousand one"}, "fine": [],
 "view": {"open": [1], "analogy": [6, 7], "back": [2, 3, 28], "job": [2, 3, 5, 8, 9, 11, 12, 14, 17, 18, 20, 21, 27], "where": [19, 24], "when": [25], "dos": [26],
  "hard": {"why a change gets lost": [3, 4, 5], "the lock comes too late": [8], "the database calculates": [9, 10, 11], "a lock before the look": [12, 13], "a version": [14, 15], "the database refuses": [16, 17], "what each way costs": [18, 19], "a list of jobs": [20, 21, 22], "two rows": [23], "no number at all": [25], "the repair": [27]}},
 "steps": S}
F = ROOT / "videos/films/txn-02"
F.mkdir(parents=True, exist_ok=True)
(F / "story.json").write_text(json.dumps(story, ensure_ascii=False, indent=1) + "\n")
(F / "commands.txt").write_text("""SELECT n FROM plants WHERE id = 7;

UPDATE plants SET n = 7 WHERE id = 7;

UPDATE plants SET n = 8 WHERE id = 7;

BEGIN;

COMMIT;

UPDATE plants SET n = n - 3 WHERE id = 7;

UPDATE plants SET n = n - 2 WHERE id = 7;

UPDATE plants SET n = n - 2 WHERE id = 7 RETURNING n;

UPDATE plants SET n = n - 6 WHERE id = 7 AND n >= 6;

UPDATE plants SET n = n - 3 WHERE id = 7 AND n >= 3;

SELECT n FROM plants WHERE id = 7 FOR UPDATE;

UPDATE plants SET n = 5 WHERE id = 7;

SELECT n, version FROM plants WHERE id = 7;

UPDATE plants SET n = 7, version = 2 WHERE id = 7 AND version = 1;

UPDATE plants SET n = 8, version = 2 WHERE id = 7 AND version = 1;

UPDATE plants SET n = 5, version = 3 WHERE id = 7 AND version = 2;

BEGIN ISOLATION LEVEL REPEATABLE READ;

ROLLBACK;

START TRANSACTION;

SELECT id, what FROM jobs WHERE state = 'open' ORDER BY id LIMIT 1;

SELECT id, what FROM jobs WHERE state = 'open' ORDER BY id LIMIT 1 FOR UPDATE;

SELECT id, what FROM jobs WHERE state = 'open' ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED;

UPDATE plants SET n = n - 4 WHERE id = 7;
UPDATE plants SET n = n + 4 WHERE id = 8;

UPDATE plants SET n = n - 3 WHERE id = 8;
UPDATE plants SET n = n + 3 WHERE id = 7;

SELECT seller, pieces, opened::time(0), saved::time(0) FROM sales WHERE plant = 7 ORDER BY saved;

SELECT id, name, n FROM plants WHERE id = 7;
""")
print(len(S), "steps,", sum(len(l.split()) for s in S for l in s["lines"]), "words")
