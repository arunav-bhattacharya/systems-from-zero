#!/usr/bin/env python3
"""The script of the film of dist-05, "He took the lock of somebody else". Run: python3 brief/gen/dist05_film.py
It writes videos/films/dist-05/story.json and commands.txt. Each output that the film shows is in brief/runs/dist-05: night.log (the real night), lock.log (the lock, one
command at a time), repairs.log (the same night with each repair), redis.log (Redis dies), rule.log (the rule in the table), database.log (a lock in PostgreSQL) and
repair.log (the morning after)."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
S = []
def step(title, picture, *lines, **k): S.append({"title": title, "picture": picture, **k, "lines": list(lines)})

step("Two letters, one invoice",
     "Paula in the hall of her house, at the letter boxes, a letter in her hands. Beside her two open letters, one under the other: “Fernpay, invoice for November, 310 dollars”, two times; only the date of arrival “today” stands over both. At the fourth sentence, a green tick “I pay this one” comes to the first letter, and a telephone sign to the other one. Behind the scene: a meeting room from above, a door with a sign “booked: 2 to 3”. Two teams stand in it at the same time, at one board, red. At the title, the door gets a small lock with digits; a team with the old code 33 stands outside before the closed door, a team with the code 34 works inside, green. Expected: “One invoice”. Wrong: “Two invoices”.",
     "Paula owns some canteens. Her guests pay with an app, and its name is Fernpay.",
     "Each month, Fernpay sends her an invoice for this service.",
     "Today she finds two letters. In both is the same invoice: November, three hundred and ten dollars.",
     "She pays one, and she calls about the other one.",
     "A program makes these letters at night. Only one computer may run it, so it takes a lock.",
     "And still, two computers did it at the same time.",
     "The topic is a lock for many computers, and its faults.",
     "In this video, you build such a lock, you break it, and you make each break harmless.",
     open={"problem": "Paula gets two letters on the same day. In both is the same invoice: 310 dollars for November. Only one computer may make the letters, and two did it.",
           "topic": "A lock for many computers",
           "promise": "You build a lock with a limit, and you find its faults one by one. You let the database refuse an old holder. And you see when you need no lock at all."})
step("Two times done",
     "The name card of Tom, “Fernpay, an app to pay with the phone”, and his laptop at home. Three equal computers come: server one, server two, server three, with small lines to many phones. Then a clock at 2:00 and a pile of 4,000 letters (one small letter in the picture is 100 letters; write this under the pile). Then two consoles side by side, “the real server one, log” and “the real server two, log”. Left: 02:00:00 begins with customer 1; 02:00:40 done, 4,000 invoices. Right: 02:00:30 begins with customer 1; 02:01:10 done, 4,000 invoices. Each line comes at its words. Last, a small sign over each pile: 2 letters for each customer, red, and under both consoles “errors: 0”.",
     "Tom is a developer at Fernpay. The company has three servers: computers that work for many people.",
     "At two o’clock at night, a job begins. A job is a program that starts by itself.",
     "It makes an invoice and a letter for each of the four thousand customers.",
     "Each server writes a log. Server one begins at two o’clock, and needs forty seconds.",
     "But server two begins too, thirty seconds later.",
     "So each customer got two letters. And no log shows an error.")
step("Three timers",
     "The three servers in a row, a small timer on each one, “02:00”. First only server one has a timer: it is dark, a cross, and the pile of letters stays empty, “no letter this month”. Then the two other timers come. Server one is dark again, and server two does the work, green. Then all three are bright, all three timers ring, and three equal letters go to one letter box, red: “3 letters for each customer”. Then a small box “taken = true” inside server one, and a wall between server one and server two. Last, an empty board comes over all three, with lines to each one: “who does it?”.",
     "Why do two servers start the same job?",
     "At first, only server one had a timer. One night, this server was down, and no letter went out.",
     "So now all three have the same timer. If one is down, another one does the work.",
     "But on a normal night, all three begin, and each customer gets three letters.",
     "So the first one must say: I do it. A variable in its program is not enough.",
     "The others cannot look into its memory. They need one place that all three can see.")
step("Only if nobody has it",
     "The three servers below, and over them the sign of Redis with one empty place for an entry. An entry is a card with two fields: name, value. Console “a test, server one”: SET lock:invoices one NX; then OK. The card fills: lock:invoices, one. At the word NX, these two letters light up, with “only if it is not there”. Console “a test, server two”: SET lock:invoices two NX; then (nil); the card stays. The card gets the picture of a closed lock with “one”. Server two gets a small round arrow, “each second”. Then server one: DEL lock:invoices, the card goes away; the row “November: done” is in the database already, before the DEL. Server two takes the lock, looks at the row, and gives the lock back. A line of time for the lock: one, then two for a moment.",
     "This place is Redis, a program that keeps small entries. Each entry has a name and a value.",
     "Server one sets the entry lock invoices to the value one. It adds the letters NX to the command.",
     "They mean: only if this entry is not there. Redis answers: OK.",
     "Server two sends the same a moment later. The answer is nil: no.",
     "This entry is the lock. Redis does one command after the other, so only one server can get it.",
     "The others ask again each second.",
     "At its end, server one writes into the database: November is done. Then it deletes the lock.",
     "The next server gets the lock, sees this word, and has no work.")
step("The server dies",
     "A line of time from 02:00:00, with one lane for each server and a lane “lock” on top. Server one works until 02:00:22, then it goes dark. The lock “one” stays, and its lane goes on and on, red, up to 02:02:30. Server two and three ask again and again: nil, nil. Then the editor with the command; at the words, PX 30000 is added in blue: SET lock:invoices one NX PX 30000. A small clock on the lock: 30, and it runs down. Then the wrong form with two commands, and a dark server between them: SET ... NX, a crash, PEXPIRE ... 30000, red. Then the line of time again: server one dies at 02:00:22, the lock goes away at 02:00:30, server two takes it at 02:00:30 and begins with customer 1. A small note on the desk of Tom: “customers 1 to 2,300: two letters!”. Last, the name under the lock with its clock: lease.",
     "Now server one dies in the middle of its work. Who deletes its lock?",
     "Nobody. The others wait for ever, and no letter goes out.",
     "So the lock gets a limit: PX, and thirty thousand milliseconds. Then Redis deletes it.",
     "Why in the same command? A server can die between two commands.",
     "Server one dies again, and at second thirty, server two gets the lock.",
     "It begins with the first customer, so some get two letters. Tom makes a note for later.",
     "A lock with a limit is also called a lease.")
step("Forty seconds with a lock of thirty",
     "Four bars for the time of the job: “when Tom chose the limit” 15 s, “September” 22 s, “October” 28 s, “November” 40 s, and a line at 30 s over all of them; the last bar goes over the line, red. Then the line of time of the real night, with the lanes lock, server one, server two. Server one works from second 0 to 40. The lock “one” ends at 30. At this moment, a question mark for server one, and no message goes to it. The lock “two” begins at 30. Server two works from 30 to 70. The part from 30 to 40 is red, “two at work”. Then two small letters fall out at second 15 and at second 45, both to Paula, customer 1500. The consoles of step 2 come back, small, and now they fit to the two lanes.",
     "In the real night, nobody died. The limit was too short.",
     "When Tom chose thirty seconds, the job needed fifteen. Then Fernpay got more customers.",
     "In October, it needed twenty-eight seconds. In November, forty.",
     "At second thirty, server one is still at work. Redis deletes its lock, and tells nobody.",
     "Server two asks, gets OK, and begins too.",
     "Paula is customer fifteen hundred. Her letters came at second fifteen and at second forty-five.")
step("Whose lock is it?",
     "The same line of time; the time mark stands at second 40. Lane “lock”: “two”. Server one is done, and sends DEL lock:invoices. Console “the real server one”: DEL lock:invoices: 1. The lock “two” falls off the lane, red. Server two goes on with its work and has no lock any more; it does not look up. In the same second, server three gets OK. Console “the real server three, log”: has the lock; November is done, so nothing to do. A small four-leaf clover “luck”. Then a second line of time, console “a test”: server one ends with an error, its DEL goes out all the same; server three begins with customer 1, while server two is at work. Under it: “3 letters for 3,900 customers”, red.",
     "At second forty, server one is done. Its last command deletes the entry lock invoices.",
     "But its own lock is gone for ten seconds. This is the lock of server two!",
     "Redis does not ask whose lock it is. It deletes it.",
     "Server two is still at work, and has no lock. So server three asks, and gets OK.",
     "This night, it was luck: server three saw that November was done.",
     "In a test, server one ends with an error, and writes no done. Then all three send letters.")
step("A room for one hour",
     "An office in soft 3D. A meeting room with a glass door, and a plate on it: “2 to 3: you”. Inside, you at a white board with a plan. A clock on the wall. At ten to three, you go out with a phone at your ear, along the corridor. The clock goes to three: the plate changes to “3 to 4: the next team”. Three people come in, wipe the board, and draw their own plan. At ten past three, you come back to the door with a sponge in your hand; over your head a small bubble “my room, my plan”. Red: your hand with the sponge at the new plan.",
     "Think of a meeting room in an office. You book it from two to three.",
     "Only one team can book it. And after the hour, it is free, also if you forget it.",
     "At ten to three, you go out for a phone call. It takes longer than you think.",
     "At three, the next team comes in, and draws its plan on the board.",
     "At ten past three, you come back. Nobody told you that your hour is over.",
     "For you, this is still your room, so you wipe the board.",
     "You are honest, and still you destroy the work of others.")
step("The old code",
     "The same corridor. The glass door now has a small box with digits. A paper in your hand: “code 33”. The next team has “code 34”; they type it, the door opens, and on the box stands “highest: 34”. You come back and type 33: the box gets red, the door stays closed, and the plan inside stays as it is, green. Then the two worlds side by side: booking = lock, hour = limit, code = number, door = database. Last, a small robot runs on and on against the closed door and smiles; a sign “look at the answer!”.",
     "So the office gets a better door. Each team gets a code, and each new code is higher.",
     "You have thirty-three. The next team types thirty-four, and the door remembers it.",
     "You come back, and type thirty-three. This code is too old, and the door stays closed.",
     "The door does not ask if you are honest. It only compares two codes.",
     "Your hour in the room is the lock with its limit.",
     "The code is a number, and the door is the database.",
     "One thing is different. You see the closed door. A program must look at the answer.")
step("A mark in the lock",
     "The card of the lock in Redis: name lock:invoices, value “one”. The value is crossed out, and a random text comes: 6f1e, in the colour of server one; the same text on a small paper in the hand of server one. Then a new start of server one: an old program and a new one on the same computer, both with the paper “one”, equal, with a question mark; then with 6f1e and b07d, and they are different. Then the line of time: at second 30, the card changes to 9c22, in the colour of server two. At second 40, server one compares its paper 6f1e with 9c22: not equal; its hand goes back, and the lock stays, green. Server three asks: nil.",
     "Tom begins with the lock. No server may delete the lock of another one.",
     "So each server writes its own mark into the lock: a random text, for example 6f1e.",
     "Why not its name? After a new start, an old program can still run beside the new one.",
     "At second thirty, server two writes its mark: 9c22.",
     "At second forty, server one looks. This is not its mark, so it deletes nothing.")
step("Look and delete in one step",
     "A close look at the line of time, around second 30. Server one sends GET, the answer is 6f1e, a tick. Then a gap, and in it the clock of the lock goes to zero, and server two puts 9c22 there. Then the DEL of server one arrives, and 9c22 falls, red. Console “a test”: GET lock:invoices: \"6f1e\"; DEL lock:invoices: (integer) 1. Then the two commands move together into one frame, “script”; other commands wait before the frame. The editor with the script, line by line: if redis.call('GET', KEYS[1]) == ARGV[1] then / return redis.call('DEL', KEYS[1]) / end / return 0. At the words, each line lights up. Console “a test, server one”: (integer) 0, and the card 9c22 stays, green. Last, two servers still at work side by side, and two letters, red: “still open”.",
     "But to look and to delete are two commands, with a gap between them.",
     "Server one looks: its own mark. In this moment, the thirty seconds are over.",
     "Server two takes the lock. Then the delete arrives, and it hits the wrong lock again.",
     "So both go into a script. Redis does it as one step.",
     "Is the value my mark? Then delete the entry. If not, answer zero.",
     "Now the lock of server two stays. But two servers were still at work.")
step("Still at work",
     "Two lines of time under each other. Above: a limit of 10 minutes; server one dies, and the others wait nearly ten minutes, grey. Below: a limit of 30 seconds. Then, inside server one, a small gear comes beside the large one: “helper”. At second 10, 20, 30 and 40, it sends a small blue message “still at work” to Redis; each time, the clock on the lock jumps back to 30. The script is the same as before, and only one line is different: PEXPIRE in place of DEL. The message at second 20 gets lost on the way (grey); the clock runs down to 10, and then the message at second 30 arrives in time. The full night: one lane for the lock, 6f1e from 0 to 40, and only server one is at work. Console “a test, all three servers”: letters: 4000, customers with a letter: 4000. Last, server one dies, its small gear stops too, and the clock runs down to zero.",
     "Is a limit of ten minutes better? Then all others wait for ten minutes if a server dies.",
     "Tom keeps thirty seconds, and adds a helper: a small part of the same program.",
     "Every ten seconds, it looks at the mark, and gives the lock thirty seconds again.",
     "Why ten? If one message gets lost, the next one still comes in time.",
     "Now the job needs forty seconds, nobody else comes in, and each customer gets one letter.",
     "If the server dies, its helper dies too, and the lock soon ends.")
step("When the helper gets no yes",
     "Server one with its two gears, large and small. Two cases under each other. Case one: the helper asks, and Redis answers 0; the card in Redis has another mark. The helper puts up a red flag “stop”. The large gear looks at the flag before each block of 100 letters, and stands still. Case two: the line to Redis is cut; no answer. A stop watch beside the helper: “last yes: 0 s”, it runs to 20, and then the same flag comes. Console “a test, server one”: 02:00:10 helper: 30 seconds again; 02:00:25 helper: no answer; 02:00:30 helper: no yes for 20 seconds; stops before customer NOYES. On the line of time, a bracket of ten seconds from the flag to the end of the lock: “time to stop”.",
     "What if the helper gets a zero? Then the lock is gone, or another server has it.",
     "So the helper says stop. The job looks at this before each hundred letters.",
     "And if no answer comes? Then it says stop twenty seconds after its last yes.",
     "Why not thirty? The job needs some time to end before the lock is gone.")
step("Sixty seconds that nobody notices",
     "Server one at second 22. Both gears stop, large and small, and the full server gets grey, with a pause sign. A small sign for a reason: a broom, “clean the memory”. Console “a test, server one”: kill -STOP. The line of time: the last message of the helper at 20, the lock goes away at 50, server two takes it at 50 with its mark 9c22 and begins. At 82, server one gets its colour back. Its own clock jumps from 22 to 82, and it does not look at it. It sends 100 letters, red. In the same moment, its helper asks and gets 0, too late for these letters. Last, a magnifying glass “is it my lock?”, a tick, a pause sign, and then the letter, red: the stop comes after the look.",
     "Is the lock safe now? Tom stops the full program of server one.",
     "This happens in real life too, for example when a program cleans its memory.",
     "The helper stops too. At second fifty, the lock is gone.",
     "Server two takes it. After sixty seconds, server one goes on.",
     "It notices nothing, and sends a hundred letters. The zero for its helper comes too late.",
     "Can it look at the lock before each letter? The stop can come right after the look.",
     "So no lock can help here. The database must say no, like the door of the room.")
step("Each holder gets a number",
     "Redis with two cards now: lock:invoices, and a new one, number:invoices, 32, with no clock on it. Server one takes the lock, and in the same frame the count goes from 32 to 33; server one gets a round plate 33. Later server two: 34. The editor with the script: if redis.call('SET', KEYS[1], ARGV[1], 'NX', 'PX', ARGV[2]) then / return redis.call('INCR', KEYS[2]) / end / return 0. INCR lights up at its word. Then the wrong form in two steps: server one takes the lock, stops, and gets its number only after server two; server one has 34, server two 33, red. Last, two small cards: “mark 6f1e or 9c22: which one is newer?” with a question mark, and “33 or 34: which one is newer?” with a tick at 34.",
     "Who has the lock is its holder. Now each new holder gets a number with the lock.",
     "Redis counts them in another entry. Server one gets thirty-three, the next one thirty-four.",
     "INCR means: one more. It stands in the script that takes the lock.",
     "In two steps, a slow old holder can get a higher number than the new one.",
     "Why not use the mark? It says whose lock it is, but not which holder is newer.")
step("The database says no",
     "The database with one row, “job: 2026-11”, and the fields “up to”, “number”, “done”. Server one writes: up to 2,300, number 33. The command, and its last line lights up: UPDATE jobs SET up_to = 2400, number = 33 WHERE month = '2026-11' AND number <= 33. Around the UPDATE and the INSERT of the 100 invoices, a bracket “one transaction: both, or none”. Then the line of time of step 14 again: server one stops at 22; server two takes the lock at 50 with 34, writes 34 into the row, and begins with customer 2,301. At 82, server one goes on and sends its write with 33; the row has 34. Console “a test, server one”: up to customer 2,400 with number 33: UPDATE 0; stops. No letter goes out. Console “a test”: letters: 4000, customers with a letter: 4000, green. The note of Tom from step 5 gets a tick.",
     "The database has a row for this job. Now the job also writes how far it is.",
     "So the next holder goes on from there.",
     "The row keeps the number too. Each write says: only if the row has no higher number than mine.",
     "The row and the invoices are in one transaction: both are saved, or none.",
     "The same stop again. Server two gets thirty-four, writes it into the row, and goes on.",
     "Server one comes back with thirty-three. The answer is UPDATE zero: no row was changed.",
     "This is no error, so the program must look at it, and stop.")
step("A letter does not come back",
     "The server on the left, the database in the middle with a closed gate “34”, and on the right, outside of the gate, a print company with its own machine, and a post car. A letter on the way in the car; a hand cannot reach it. Then the moment between two steps: the row says “up to 2,300”, the server goes dark, and a pile of 100 letters is missing, a dotted outline, red. Then the other order: first the letters, then the crash, then the same 100 letters again, red. Then the cure: each letter gets a label: “2026-11-1500”, blue. The print company has a list; the letter of Paula comes two times; the label is on the list already, and the other one is not printed. Console “a test”: open: 100, new letters: 0, the print company knew the key already: 100. Last, a small bank with the same kind of list.",
     "But the letters go to a print company, and it knows no number.",
     "What if server one dies after the invoices are saved? Then a hundred letters are missing.",
     "First the letters, and then the invoices? Then a crash sends the same hundred again.",
     "So each letter gets a key: a short text for one piece of work. Here, it is customer and month.",
     "The print company keeps a list of the keys, and prints each one only one time.",
     "Now a letter can go out again, and it does no harm.")
step("Redis dies too",
     "Redis on one computer, and a copy of it on another one; each change goes over a line from Redis to the copy, a moment later. Both say: number 32, no lock. The line breaks for a moment. Server one takes the lock: Redis says 6f1e and 33; the copy still says 32 and nothing. Redis goes dark. The copy gets a crown, “takes over”. Console “a test, the copy”: GET lock:invoices: (nil). Server two sends the script: (integer) 33. Two servers stand side by side, both with the plate 33, red. The row in the database, number <= 33: it lets both in, red. Last, a pair of scales: on one side “double work: fine”, on the other side “money: not enough”.",
     "Redis can die too. So many teams have a copy of it, which gets each change a moment later.",
     "Server one takes the lock, with thirty-three. Then Redis dies, before the copy knows it.",
     "The copy takes over. It has no lock, so server two also gets OK.",
     "And its number? Also thirty-three, because the count got lost too. The database lets both write.",
     "This is fine for double work, but not for money.")
step("Five of them?",
     "Five small Redis signs in a row, with no lines between them. Server one sends its mark to all five; three cards fill, and a counter says 3 of 5: OK. Server two gets only two: no. One of the five goes dark; 3 are still left. The name over it: Redlock. Then two papers side by side, each with its year, 2016. Left “Martin Kleppmann”: a clock that jumps, a pause sign, and “no number that grows”. Right “Salvatore Sanfilippo, who made Redis”: clocks that run at about the same speed, and “a pause breaks each lock with a limit”. Last, the stop of sixty seconds goes through all five cards; they all end, and a second holder stands there.",
     "Do more copies help? One known way has five Redis programs that do not know each other.",
     "A server has the lock only if three of five say yes. This way is called Redlock.",
     "Martin Kleppmann, a researcher, wrote: it depends on clocks, and it gives no higher number.",
     "The maker of Redis answered: the clocks must only run at about the same speed.",
     "So five programs help when one of them dies, but not when your server stops.")
step("Double work, or double money?",
     "Tom at his desk, a paper with one question: “What happens if two do it?”. Two ways: “double work” with a small lock, green; “double money” with a red sign. Then the table invoices with the columns customer, month, amount, state. The command comes line by line: CREATE UNIQUE INDEX one_invoice ON invoices (customer, month). A small guard sits down at the table: “one for each customer and month”. Then the lock is taken away, and all three servers begin at two o'clock. Server one saves 1500, 2026-11, 310: INSERT 0 1. Server two tries the same row: INSERT 0 0; the command has “ON CONFLICT DO NOTHING”, blue. Console “a test, three servers, no lock”: server one: MADE1 invoices made here; server two: MADE2; server three: MADE3. Invoices: 4,000. Letters: 4,000, green.",
     "Now Tom asks the first question of all. What if two servers do the job?",
     "Only double work? Then a simple lock is enough. But two invoices are double money.",
     "What must be true? One invoice for each customer and month.",
     "This can be a unique rule of the table: the database refuses the same customer and month again.",
     "Now all three servers start, with no lock at all. Server one saves the invoice of Paula.",
     "Server two tries the same, and gets zero rows. The command says: on conflict, do nothing.",
     "At the end, the table has four thousand invoices, and each customer has one letter.")
step("First save, then send",
     "Three stations from left to right: “save the invoice: open”, “send the letter, with its key”, “write: sent”. The invoice of Paula goes through them, and its state changes from open to sent. Server two stands at the first station with zero rows, and turns around: no letter. Then a crash between station one and two: the server goes dark, the row stays “open”, and no letter is out. Then a crash between two and three: the row is “open” too, and the letter is out. The two rows side by side look equal, a question mark. Then a clock “each five minutes” and a small worker with a list “open for too long”; it sends both letters again, with their keys. The print company prints the first one; at the other one, the key is on the list: nothing. Console “a test”: open: 100, new letters: 100; and: open: 100, new letters: 0. Both rows: sent, green.",
     "Who sends the letter? Only the server that saved the invoice.",
     "First it saves the invoice, with the word open. Then it sends the letter. Last, it writes: sent.",
     "A crash before or after the letter? The invoice stays open, and both look the same.",
     "So each five minutes, a small job takes the invoices that are open for too long.",
     "It sends each letter again, with the same key. A missing letter now goes out.",
     "And if it was sent before? The print company knows the key, and prints nothing.")
step("A lock in the database",
     "The database PostgreSQL with a small lock on its side, and a line, “connection”, to server one. Console “a test, server one”: SELECT pg_try_advisory_lock(11); t. Server two: f. No clock on this lock. Then server one dies: its line goes away, and the lock with it, in the same moment; server two gets t. Console: 02:00:22 server one is killed; 02:00:DBKILL server two: has the lock. Then the other side: server one gets grey, pause sign, its line stays, and the lock stays; server two: f, f, f; an hour glass. Then the database cuts the line; the lock is free, server two begins. Server one comes back, and its write runs into the cut line: error, red for server one, green for the table.",
     "Do you want a lock too? PostgreSQL, the database of Fernpay, can give you one.",
     "This lock has no limit. It belongs to the connection between the server and the database.",
     "The program of server one dies? Its connection ends, and the lock is free at once.",
     "But a server that only stops keeps its connection and the lock, and all others wait.",
     "If the database ends this connection, the old server cannot write with it any more.")
step("When must somebody wake up?",
     "A table “times of the job”: August 20 s, September 22 s, October 28 s, November 40 s. A line for the limit at 30 s. First way, “no helper”: the line goes up to 80, two times the longest bar. Other way, “with the helper”: the line stays at 30, and beside it a small bar “longest stop of the program: 2 s (an example)”. Then a telephone beside a bed, and two cards come, each one at its word: “10 past 2, and not done”; “a zero: for the helper, or from the database”. The first card gets a thick blue frame. Last, a dark server with no log at all, “errors: 0”, and the telephone rings all the same.",
     "How long must your limit be? Tom now saves the time of each run.",
     "With no helper, he takes two times the longest run.",
     "With the helper, the limit must be longer than a normal stop of the program.",
     "A monitor is a program that watches the others. It calls Tom at night.",
     "It calls if the job is not done at ten past two, or if somebody got a zero.",
     "A job that never starts writes no error.")
step("Six faults, six repairs",
     "One table that fills row by row, three columns: “what goes wrong”, “what stops it”, “where”. 1: the server dies, and the lock stays | a limit, in the same command | Redis. 2: it deletes the lock of another one | a mark, and a script | Redis. 3: the job is longer than the limit | a helper | the server. 4: the server stops, and wakes up | a number | the database. 5: the lock itself gets lost | a unique rule | the database. 6: a crash between the invoice and the letter | the word open, and a key | the database and the print company. The rows 1 to 3 get a bracket “saves work”, the rows 4 to 6 a bracket “keeps it right”. Then a small way with two questions: “Does double work hurt nobody? No lock.” “Can a table check it? The rule first.”",
     "The server dies with the lock: a limit.",
     "It deletes the lock of another one: a mark, and one script.",
     "The job is longer than the limit: a helper.",
     "The server stops, and wakes up: a number that the database checks.",
     "The lock itself gets lost: a unique rule.",
     "A crash before the letter: the word open, and a key.",
     "And when do you need no lock? If double work is cheap, and harms nobody.",
     "Or if a table can check the rule. Then begin with the rule.")
step("All parts in one picture",
     "One map. Left: three servers with their timers, and in server one the helper. Above the middle: Redis with two entries, lock:invoices with its clock and 9c22, and number:invoices 34. In the middle below: the database with the row of the job (up to, number 34) and the table invoices with its guard. Right: the print company with its list of keys. Ways light up at their words: timer to Redis; Redis to server (34); helper to Redis; server to the row and the table; server to the print company; a small job with a clock from the table to the print company. Last, server one comes back with 33: the row says no, red, and the map stays green.",
     "All parts in one picture. One server gets the lock and its number, and its helper keeps it.",
     "The server saves the invoices, and how far it is.",
     "The database refuses an old number, and an invoice that is there already.",
     "Then each letter goes out with its key, and a small job looks for what is still open.",
     "So the lock saves work. The database and the keys keep it right.")
step("The morning after",
     "Console “a copy of the real database”. First the rule: CREATE UNIQUE INDEX ...; ERROR: could not create unique index, red. Then the search by customer and month: 4,000 customers with two invoices, and three groups: none paid 1,360; one paid 2,500; both paid 140. Paula stands at the group “one paid”: of her two rows, the paid one stays, and the other one gets “cancelled”, grey. Then the group of 140: 140 rows “back-...” go out, each with its money. The same program runs again: UPDATE 0, INSERT 0 0. Then a letter: “You got two letters for November. Please pay only one.” Then a late payment for a cancelled invoice comes, and one more row “back-...” goes out. Last, the rule again: CREATE INDEX, green.",
     "And the double invoices of November? Tom wants to add the rule, and the database says no.",
     "The table still has two invoices for each customer.",
     "He deletes nothing. He changes one of each pair to cancelled, and he keeps a paid one.",
     "One hundred and forty customers paid both. They get one payment back, and it has a key too.",
     "All customers get a message: please pay only one. And now the rule goes into the table.")
step("Dos and don’ts",
     "Two cards: Do with three rows, and Do not with three rows.",
     "Do put the limit into the command that takes the lock, because a crash can come between.",
     "Do write a random mark into the lock, because only this says whose lock it is.",
     "Do let the database check what must be true, because a server can stop at any moment.",
     "Do not trust an old limit, because jobs get longer.",
     "Do not delete a lock with another mark, because it belongs to another server.",
     "Do not protect money only with a lock, because each lock can fail.")
step("One letter",
     "The hall of step 1 again, Paula at the letter boxes. One letter in her hands: “Fernpay, invoice for December, 325 dollars”; behind her, the other letter box places are empty. Then the console “the real servers, log of this night” with four lines: server one: has the lock, number 41; server one: no line for 60 seconds; server two: has the lock, number 42; server one: UPDATE 0, stops. Under it: customers 4,100, letters 4,100, green. Behind the scene again: the meeting room, the new team at its board, and the closed door with “highest: 42”. Your turn: an editor with two lines: “-- what must be true?” and “CREATE UNIQUE INDEX ...”.",
     "One month later, Paula finds one letter, with the invoice for December.",
     "In this night, server one stopped for a minute.",
     "Server two went on. Then server one came back, and the database said: UPDATE zero.",
     "Four thousand one hundred customers, and four thousand one hundred letters.",
     "Now it is your turn. Look for a lock in your code. What happens if two have it at once?",
     "Double money? Then write down what must be true, and put it into the table as a rule.")

story = {
 "slug": "dist-05", "lesson": "dist-05", "title": "He took the lock of somebody else", "style": 2,
 "claim": "A lock with a limit can end too early. So delete only your own lock, and let the database refuse what an old holder writes.",
 "idea": "Paula gets two letters with the same invoice, because two servers did the job of the night. Tom builds the lock from the start, and each version has a fault: no limit, a limit that is too short, a delete of the lock of somebody else, a gap between two commands. A mark, a script and a helper repair these. Then he stops the full program for sixty seconds, and no lock can help any more. A meeting room shows one time, in steps 8 and 9, what an old holder does, and why the door must say no. A higher number for each holder lets the database refuse. Then the film asks the question that comes first: what must be true? One invoice for each customer and month is a rule in a table, and it needs no lock. The morning after gets its repair too, and at the end Paula gets one letter.",
 "map": [["The lock", "The booking of the room"], ["The limit", "One hour"], ["The number of the holder", "The code for the door"], ["The database that refuses", "The door"]],
 "limits": [
  "You see that the door of the room is closed. A program sees only UPDATE 0, and this is no error. Its code must look at it.",
  "The door stops you before you come in. The database stops only a write into its own rows. A letter goes another way, so it needs a key.",
  "The three servers of the tests are three containers on one Mac, with PostgreSQL, Redis and a table that plays the print company. The 30 and the 40 seconds of the steps 2 to 16 and 22 are real in the test. Steps 20, 21 and 26 ran ten times quicker: 3 and 4 seconds.",
  "The servers of a test ask for the lock 0.3 seconds one after the other, so that server one is always the first. In real life, chance decides.",
  "The times 15, 20, 22 and 28 seconds, the customers of October and the night with no letters are examples. 4,000 customers with 100 in each second are 40 seconds.",
  "Many programs ask for the lock only one time at two o’clock, and then they give up. Then nobody takes over when a server dies. Here, the others ask again each second.",
  "In step 3, three servers with no lock made 12,000 letters in the test.",
  "In step 5, the real job was still short. In the test, it needs 40 seconds, so server three comes in too at second 60.",
  "In step 7, the test with the error: server one fails at its last hundred letters. LETTERS3",
  "The marks 6f1e and 9c22 have only four signs, so that you can read them. A real mark is a long random text, for example a UUID. The marks in the logs are different in each run.",
  "Since version 8.4, Redis has a command for look and delete in one step: DELEX with IFEQ. It does the same as the script. The page shows both.",
  "In step 12, the last message of the helper comes at second 30 or 40. It depends on some milliseconds.",
  "In step 13, Redis itself is stopped from second 12 to second 52. The job stopped before the lock was gone in this test. A program that stops at the wrong moment can still be too late. Then only the database helps.",
  "In step 14, the program is stopped with a signal (SIGSTOP). A memory clean-up, a virtual machine that is moved and a laptop that sleeps look the same from inside. Most such stops are much shorter than a minute. The video about stops shows the causes.",
  "In step 14, 100 letters go out two times after the stop, because the job looks at the sign of the helper before each hundred. And server two begins with the first customer, so the letters up to the stop go out two times too.",
  "In step 16, server one can also stop in the middle of its transaction. Then its lock on the row stays, and server two waits for the row. PostgreSQL has a setting that ends such a transaction (idle_in_transaction_session_timeout).",
  "In step 18, the line to the copy was cut in the test, so that the change could not arrive. In real life, the moment is mostly some milliseconds long.",
  "Redis with its normal settings also forgets the lock when it is killed and starts again. Measured: the lock was gone, and the next holder got 33 again.",
  "In step 19, nothing is measured. The sources are the text of Martin Kleppmann and the answer of Salvatore Sanfilippo, both from 2016. Both say that a long stop is a problem of each lock with a limit. Today, the page about locks in the documentation of Redis names both texts, and asks for a higher number for each holder.",
  "With the unique rule, Tom does not need the number for the invoices. He keeps it for the row of the job, because this row is written again and again. A late write can turn it back.",
  "In step 20, the three servers made MADE1, MADE2 and MADE3 invoices in this run. Each run is different, and the sum is always 4,000.",
  "In step 21, a letter can also be on its way when the small job looks. With its key, this is harmless. If the other company takes no key, a person must compare the lists.",
  "In step 22, a computer that loses its power cannot end its connection. With the normal setting of Linux, the database asks the other side only after 7,200 seconds of silence, two hours. You can make this shorter.",
  "In step 23, the double time and ten past two are choices of Tom. Measure the stops of your own program before you choose a limit.",
  "In step 26, the numbers of the paid invoices are an example. The commands ran on a test table with 8,000 invoices.",
  "Step 28 is an example in the form of the logs of step 16. All names, amounts and the company are invented. All tests ran on one Mac, 1 January 2027, with Redis 8.10.3, PostgreSQL 18.7 and Python 3.14 in Docker."],
 "poster": "1.7",
 "say": {"Fernpay": "Fern pay", "PostgreSQL": "post gress", "Redis": "reddis", "NX": "N X", "PX": "P X", "nil": "nill", "INCR": "increment", "6f1e": "six F one E", "9c22": "nine C twenty-two", "UPDATE": "update", "ON CONFLICT DO NOTHING": "on conflict, do nothing", "Kleppmann": "Klepp mann", "Redlock": "red lock"}, "fine": ["meeting"],
 "view": {"open": [1], "analogy": [8, 9], "back": [2, 3, 28], "job": [2, 4, 5, 7, 11, 12, 14, 16, 20, 22, 26], "where": [24, 25], "when": [24], "dos": [27],
  "hard": {"why two servers": [3, 6], "the lock": [4, 5], "the lock of somebody else": [7, 10, 11], "the limit": [12, 13, 23], "a stop of sixty seconds": [14], "the number": [15, 16], "what the number does not protect": [17, 21], "Redis itself dies": [18, 19], "a rule and no lock": [20], "a lock in the database": [22], "the repair": [26]}},
 "steps": S}
import re
RUN = ROOT / "brief/runs/dist-05"
log = {}
for n in ("night", "lock", "repairs", "redis", "rule", "database", "repair"):
    log[n] = (RUN / f"{n}.log").read_text() if (RUN / f"{n}.log").exists() else ""
    if not log[n].rstrip().endswith(f"== end of {n}.sh"): print("NOT READY:", n)
def part(n, k): return re.split(r"^== (?=\d)", log[n], flags=re.M)[k]
V = {"LETTERS3": "Measured: 3,900 customers got three letters, and 100 got two."}
assert "3900 customers with letters: 3" in part("night", 2) and "100 customers with letters: 2" in part("night", 2)
for i, n in enumerate(("one", "two", "three"), 1): V[f"MADE{i}"] = re.search(rf"server {n}: done, ([\d,]+) invoices", part("rule", 2))[1]
assert sum(int(V[f"MADE{i}"].replace(",", "")) for i in (1, 2, 3)) == 4000
m = re.search(r"stops before customer ([\d,]+)", part("repairs", 8)) if log["repairs"].count("\n== ") >= 8 else None
V["NOYES"] = m[1] if m else "NOYES"
m = re.search(r"(\S+) server two: has the lock", part("database", 2)) if log["database"].count("\n== ") >= 2 else None
V["02:00:DBKILL"] = m[1] if m else "02:00:DBKILL"
for a, b in V.items():
    story["limits"] = [t.replace(a, b) for t in story["limits"]]
    for s in S: s["picture"] = s["picture"].replace(a, b)
N = len(S); assert story["view"]["dos"] == [N - 1]
F = ROOT / "videos/films/dist-05"
F.mkdir(parents=True, exist_ok=True)
(F / "story.json").write_text(json.dumps(story, ensure_ascii=False, indent=1) + "\n")
(F / "commands.txt").write_text("""SET lock:invoices one NX

SET lock:invoices one NX PX 30000

DEL lock:invoices

GET lock:invoices

kill -STOP $(cat /tmp/pid)

SELECT pg_try_advisory_lock(11);

UPDATE jobs SET up_to = 2400, number = 33
WHERE month = '2026-11' AND number <= 33;

CREATE UNIQUE INDEX one_invoice
ON invoices (customer, month)
WHERE state <> 'cancelled';

INSERT INTO invoices (customer, month, amount, state)
VALUES (1500, '2026-11', 310, 'open')
ON CONFLICT (customer, month)
WHERE state <> 'cancelled' DO NOTHING;
""")
print(N, "steps,", sum(len(l.split()) for s in S for l in s["lines"]), "words", V)
