#!/usr/bin/env python3
"""The script of the film of enc-03, "The telephone number that goes away". Run: python3 brief/gen/enc03_film.py
It writes videos/films/enc-03/story.json and commands.txt. Each output that the film shows is in brief/runs/enc-03: demos.log (the programs of labs/flow), film.log (the five steps in PostgreSQL 18) and extra.log (ten million customers)."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
S = []
def step(title, picture, *lines, **k): S.append({"title": title, "picture": picture, **k, "lines": list(lines)})

step("The telephone number that goes away",
     "Edith in her armchair at the window, the phone in her hand. The screen: “My daughter: 01632 960142”, and a small line “Saved”. A small calendar goes from Monday to Tuesday, and the place for the number is empty. She types it again, “Saved”; the calendar goes to Thursday, empty again. Behind the scene: two people at two typewriters copy the same letter. The form of the older one has one line less. In the copy, the line with the telephone number is missing, in red. Expected: “Number stays”. Wrong: “Number is gone”. At the title, the older one changes only one word in the letter and leaves all other lines. The telephone number is there, in green.",
     "Edith is retired. In her payment app, she saves the telephone number of her daughter.",
     "It is for an emergency. The page says: saved.",
     "The next day, it is gone. She types it again, and two days later, it is gone again.",
     "No program reports an error. But an older one writes the same data, and does not know the number.",
     "The topic is a change that two versions of a program must survive, an old one and a new one.",
     "In this video, you find the lost number, and you move data while all people use the app.",
     open={"problem": "An app saves a telephone number, and it is there. The next day, it is gone, and no program reports an error.",
           "topic": "Old and new programs on the same data", "promise": "You let an old and a new program write the same data and lose nothing. You move data to a new place in five steps, each with a way back. And you add a column with nearly nobody waiting."})
step("One customer, two programs",
     "Olivia, a round portrait with her name. Then the table customers with one row: id 42, name Edith, settings {\"lang\": \"en\", \"text\": \"normal\"}. A small counter: 500,000 rows. The document opens like a card: lang: en, text: normal, each at its word. From the left comes the profile page (team of Olivia), from the right the settings page (another team); both have an arrow to the same card. At the last sentence, a third field slides into the card: phone: 01632 960142, and a small label “new since Monday” at the profile page.",
     "Olivia is a developer at Fernpay, the company of this app. It has five hundred thousand customers.",
     "The database keeps one row for each of them. Edith is customer forty-two.",
     "One column of this row is a document: a text with named fields that the database can read.",
     "The field for the language says English. The field for the size of the letters says normal.",
     "Two programs write this document. The settings page changes the language and the letters.",
     "It belongs to another team. The profile page belongs to the team of Olivia.",
     "On Monday, her team made it new. Since then, it also writes a third field: the phone.")
step("Who saved last?",
     "The terminal with the table of changes for customer 42, four rows, one at each sentence: Mon 10:02 profile page, with the phone. Tue 16:40 settings page, {\"lang\": \"en\", \"text\": \"large\"}, no phone, red. Tue 18:15 profile page, with the phone. Thu 09:30 settings page, no phone, red. In the two red rows, an empty place stands where the phone was.",
     "Fernpay writes each change into a second table, with the time and the program. Olivia looks at it.",
     "On Monday morning, the profile page saved the number. It is in the document.",
     "On Tuesday, Edith made the letters larger, on the settings page. After this, the phone is gone.",
     "In the evening, she typed the number again. On Thursday, the same again.",
     "But the settings page does not know this field. How can it delete it?")
step("Read all, change one, write all",
     "An editor with the old code of the settings page, in Java: record Settings(String lang, String text) {} then Settings s = json.readValue(stored, Settings.class); then s = new Settings(s.lang(), \"large\"); then save(json.writeValueAsString(s)); Each statement lights up in blue at its sentence. Beside it the document with three fields; it goes through a mask with two holes, “lang” and “text”; the phone stays outside and gets grey.",
     "Olivia opens the code of the settings page.",
     "It has a class with two fields: the language, and the size of the letters.",
     "The program reads the full document of the customer, and it fills this class.",
     "The phone has no place in the class. Many programs are told to ignore a field like this.",
     "So no error comes. The program changes the letters, and writes the class back as the document.",
     "Two fields go in. The old document had three, and the new one takes its place.")
step("One round, and the number is gone",
     "The terminal. Olivia types ./gradlew -q :flow:demo -Pmain=sfz.enc.l03.demo.SaveDemo -Pargs=\"old\". The real output, three lines, one at each sentence: before: {\"lang\": \"en\", \"text\": \"normal\", \"phone\": \"01632 960142\"}, reads: Settings[lang=en, text=normal], after: {\"lang\": \"en\", \"text\": \"large\"}. The phone in the first line gets red at the third one. Then the name as a small card: “full record written back”.",
     "Is this really the cause? Olivia runs the same code on her own computer.",
     "Before, the document has the language, the letters and the phone.",
     "The old program reads two of the three.",
     "After that, the letters are large, and the phone is gone.",
     "This is the fault: it writes the full record back.",
     "An old program that does this deletes each field that it does not know.")
step("Why both run at the same time",
     "First a calendar of two weeks with two rows: profile page, a green flag on the first Monday; settings page, a flag on Thursday of the next week. The ten days between them get a red band: “old and new”. Then one program as a card with six small copies, all grey. A clock: 10:00, 6 old. 10:03, the first copy stops, and comes back in blue. 10:06, the second. 10:09: 3 old, 3 new, a small freeze. 10:18: 6 new. A phone taps again and again, and each time another copy answers.",
     "Why does an old program run beside a new one at all?",
     "First, each team has its own day for a new program. We call this a release.",
     "The settings page gets its release ten days after the profile page. So for ten days, both write.",
     "Second, one program runs in six copies, so that the app still works when one computer breaks.",
     "All six at the same moment? Then the app stops for some minutes.",
     "So one copy stops, and it comes back with the new program. Then comes the next one.",
     "With three minutes for each copy, this takes eighteen minutes. It is called a rolling update.",
     "In this time, a tap can go to an old copy or to a new one.")
step("How many numbers go?",
     "Six copies, three grey (old) and three blue (new). A dice decides the way of each change. Then a square of 100 small phones. After change 1, half of them get red: 50. After change 2, half of the rest: 75. Then a jump to change 5: three green ones are left. Below, the real line of the demo: 3 of 6, 50.4%, 74.7%, 96.6%. At the last sentence a small room “test” with six blue copies: 0%, a green tick, and a question mark.",
     "Now the settings page gets its new program too, one that knows the phone.",
     "A careful team stops in the middle for a day. So three of the six copies are old.",
     "Edith changes her letters. Three of six: with a chance of one half, an old copy gets it.",
     "So when each customer makes one change, half of the numbers are gone.",
     "After two changes, only a quarter is left. After five, it is one of thirty-two.",
     "Olivia plays five changes with ten thousand customers. About ninety-seven percent go away.",
     "And the test before the release? There, only new programs ran. So it did not find the fault.",
     "A release is not one moment. It takes time, and the data must survive this time.")
step("Change only your own field",
     "The console of the database. Olivia types: UPDATE customers SET settings = jsonb_set(settings, '{text}', '\"large\"') WHERE id = 42; Three parts light up, each at its word: settings = the document, '{text}' = the field, '\"large\"' = the new value. Beside it the document card: only the field text opens, normal goes out, large comes in. The phone does not move, and gets a green tick.",
     "How can the old program leave the phone alone? It does not write the full document any more.",
     "It sends one command to the database: in this document, set this one field.",
     "The command names the document, the field, and the new value. All other fields stay as they are.",
     "The old program still does not know the phone. But now it cannot delete it.",
     "So change only the field that belongs to you.")
step("Two taps at the same moment",
     "Two small programs, A and B, and the document in the middle. Left half, “write all”: both read {en, normal, phone} at the same moment. A writes large, B writes its own copy: fr, normal. The “large” of A gets red and is gone; the phone stays. Right half, “one field each”: A sets text, B sets lang, both stay, green. The two real outputs stand below: {\"lang\": \"fr\", \"text\": \"normal\", ...} and {\"lang\": \"fr\", \"text\": \"large\", ...}.",
     "This has one more advantage. Two programs can change the same customer at the same moment.",
     "One changes the letters, and the other one the language. Both read the full document first.",
     "The first one writes large letters. The second one still has the document from before.",
     "It writes French, and the old size of the letters. So the change of the first one is lost.",
     "With one command for each field, the database does one after the other, and both changes stay.",
     "This fault is called a lost update, and another lesson builds it up.")
step("Keep what you do not know",
     "An editor with two statements: ObjectNode s = (ObjectNode) json.readTree(stored); and s.put(\"text\", \"large\"); The document as a small tree: a knot at the top, and three leaves: lang, text, phone. The leaf text changes, the leaf phone stays; a label “unknown, but kept”. Then the terminal: CopiesDemo keep, the table with 0.0% in each row. Last, the calendar: Thursday of the next week gets a green flag at the settings page, and the field phone on the profile page is covered until then.",
     "Sometimes a program needs the full document, for example when it comes as a file or a message.",
     "Then do not put it into a small class. Read it into a tree: all fields, with their names.",
     "The program changes the one field that it knows, and it writes the tree back.",
     "The phone is still in it, as a field that the program does not know, but keeps.",
     "Olivia tests this as the old program, with ten thousand customers and five changes each.",
     "At each step of the update, not one number is lost.",
     "The next release of the settings page changes only its own field.",
     "Until its last old copy is gone, the profile page hides the phone. So nobody can lose it.")
step("A place of its own",
     "The row of Edith again. Three more small programs appear around the document: “letters”, “mail”, “help desk”, each with a pen. Then a new empty column phone comes beside the document, and the number moves into it; a pen on the document cannot reach it. Then the shortcut: a moon, “in one night”. Two copies look at Edith: the old copy looks into the document and sees nothing, red; the new copy sees 01632 960142. The real line: old_copy (empty), new_copy 01632 960142.",
     "Now comes a harder change. Olivia wants to give the phone a column of its own.",
     "Then no program that writes the document can hurt it.",
     "Her first idea: move all the numbers in one night, and start the new program.",
     "She tries it in a test database, and she looks with both programs.",
     "The new program finds the number in the column. The old one looks into the document: nothing.",
     "And when an old copy saves a number, it goes into the document. The new one never sees it.",
     "For eighteen minutes, people again miss their numbers. Does she need a night with the app closed?")
step("The old bridge and the traffic",
     "A river in a city, one old stone bridge, and a steady row of small cars in both directions. A worker with a plan. In a thought bubble, the bridge is gone, and two long rows of cars stand at both sides, red. The bubble goes away. Beside the old bridge, the first pillars of a new one come out of the water. The cars still drive over the old one.",
     "Think of a city with one old bridge. It is too narrow. Each day, ten thousand cars need it.",
     "The simple way: take the old one away, and build a wider one at the same place.",
     "But then no car comes over the river for two years.",
     "So the city builds the new bridge beside the old one. This costs more space, and more money.",
     "But the old bridge stays open, and no car must wait.")
step("Both are open",
     "Both bridges are ready. On the new one, the first cars. At the fork, two drivers: one with an old map takes the old bridge, one with a new map takes the new one. Then a crack shows on the new bridge, a red sign, and all cars go over the old one again. The sign goes, and the cars come back. At the last sentence, the last car leaves the old bridge, and workers take it away, stone by stone.",
     "Then the new bridge is ready, and both are open. Some drivers still have an old map.",
     "They take the old bridge, and this is fine. They arrive too, and nobody must give them a new map.",
     "And if the new bridge has a fault? Then a sign sends all cars over the old one again.",
     "When no car comes over the old bridge any more, the city takes it away. This comes last.",
     "At each moment, one way is open, and until the last step, the city can go back.",
     "And no driver must change on a fixed day.")
step("First more, then less",
     "Left, small, the two bridges. Right, the row of Edith with two places: the document and the column. Lines join them: old bridge = the phone in the document, new bridge = the column phone, cars = the copies of the program. Then the place where the picture stops: one car, one bridge; but one change, two arrows, into both places; without the second arrow, the column gets grey: “old”. Below, the two words: expand, more; contract, less.",
     "For Olivia, the old bridge is the phone in the document. The new bridge is a column for the phone.",
     "The cars are the old and the new copies of the program.",
     "One thing is different. A car uses one bridge, but a new number must go into both places.",
     "If not, one of them has an old number.",
     "So first she has more: two places. Later she has less: one place.",
     "This way is called expand and contract. Olivia does it in five steps.")
step("Step one: a new column",
     "The console. Olivia types ALTER TABLE customers ADD COLUMN phone text; Above it the table before: three rows, 42, 43 and 44, with id and settings; 43 has no phone. After: the same rows, with a third column phone, empty. A small list of columns beside the table gets one new line; the rows do not move. Two bars: new column 1 ms, a time for each row 330 ms. Last, the old program writes into settings: green tick. And a small arrow back: DROP COLUMN.",
     "Step one: she adds a column for the phone. The command is ALTER TABLE.",
     "Before, each customer has a document. After that, each one also has an empty place for the phone.",
     "In a test, this took one millisecond, with five hundred thousand customers. Why so quick?",
     "The database only adds a name to its own list of columns. It does not write the rows.",
     "Not each change is like this. If each row gets its own time, the database writes all rows.",
     "What about the old copies? They never name the new column, so they still work.",
     "And the way back? Delete the column. It is empty, so nothing is lost.")
step("One millisecond, and nobody can read",
     "A time line from 0 to 9 seconds with three rows. Report: a long bar from 0 to 8. ALTER: asks at 1, a grey waiting bar until 8, then a thin green line. Readers: small green dots, and from 1 on they pile up behind the ALTER, in red. Beside it three people at one door: the report is in the room, ALTER stands at the door with a sign “alone”, the readers stand behind it. Below, the real bars, one for each second: about 100, 100, 100, 9, 0, 0, 0, 0, 0, 0, then 800.",
     "So she sends it to the real database. For seven seconds, no customer page opens. What happened?",
     "You know a lock: who has it may work, and others wait. Readers share one, so all go in.",
     "But ALTER changes the form of the table. So it needs the table alone.",
     "At this moment, a report read the same table. It took eight seconds, and kept its lock to the end.",
     "ALTER came one second after its start. So it waited for seven seconds.",
     "Then came the readers. They fit together with the report. Why did they wait?",
     "The database has a line. ALTER asked first, so new readers stand behind it.")
step("A limit for the wait",
     "The terminal: SET lock_timeout = '2s'; then the ALTER, then after two seconds the real answer: ERROR: canceling statement due to lock timeout. The time line again: the grey bar of ALTER ends at 3, the readers behind it go in, green; their wait: 1 to 2 seconds. At 9, ALTER comes again: 3 ms, green. A small loop beside it: “try, wait a bit, try again”.",
     "Olivia can say how long ALTER may wait in the line. She sets a limit of two seconds.",
     "Now ALTER waits for two seconds, and then it gives up with an error. Nothing is changed.",
     "The line is free, and the readers go in. They waited for two seconds at most, and not for seven.",
     "After the report, she tries again. ALTER gets the table, and it is ready in some milliseconds.",
     "So: a short limit, a pause, and another try. Do this with each ALTER on a busy table.")
step("Step two: write both places",
     "An editor with one SQL statement of the new program: UPDATE customers SET settings = jsonb_set(settings, '{phone}', '\"01632 960777\"'), phone = '01632 960777' WHERE id = 43; Two arrows from the one statement to the two places. The table: customer 43 has the number in both places, green. Customers 42 and 44 have it only in the document; their column is empty. Above, the six copies change one after the other; the old ones write only the left place, the new ones both, and all read the left one.",
     "Step two is a release. The new program writes each number into both places, with one command.",
     "It still reads the old place, so a customer sees no difference.",
     "Here, customer forty-three saves a number. It is in the document, and in the column.",
     "In the update, old copies still write only the document. This is fine, because all copies read it.",
     "The way back: take the old program again. The document has each number.",
     "But look at Edith. She saves nothing, so her new place is still empty.")
step("Step three: fill the old rows",
     "Two ways, one below the other. Above: one big statement goes over a long row of 10 million small blocks from the left to the right; each block that it passed gets a small closed lock, and all locks open together at the end: 21 s. Edith taps on block 42 at second 2, and her wheel turns for 19 s, red. Below: the 500,000 customers as 100 blocks. One block lights up for a short moment, then a pause, then the next; Edith taps, and it works at once, green. A clock: 100 x 0.1 s = 10 s, and 2 s of work.",
     "Step three: she fills the column with the numbers of the old rows.",
     "She can do this with one command for all customers. Then each changed row is locked until the end.",
     "In a test with ten million customers, this took twenty-one seconds.",
     "Edith saved her letters in this time, and her page waited for nineteen seconds.",
     "So Olivia fills in parts: five thousand customers, a short pause, and the next five thousand.",
     "Five hundred thousand customers are one hundred parts, and each pause is a tenth of a second.",
     "That is ten seconds of pauses, and two of work. The slowest save took about thirty milliseconds.",
     "The way back? Nobody reads the column yet, so she can stop at any time.")
step("Count before you go on",
     "The console: SELECT count(*) AS different FROM customers WHERE phone IS DISTINCT FROM settings->>'phone'; the answer: 0, green. Then a small replay, “too early”: customer 44 gets filled, 960144 in both places; then an old grey copy writes 960666 into the document only. The two counters: empty places 0, green; different places 1, red. Then the order as two cards: first all copies new, then fill.",
     "Is the column now complete? The database can count: in how many rows are the two places different?",
     "The answer must be zero.",
     "Why not count the empty places? Say she fills too early, and one old copy still runs.",
     "Then customer forty-four gets a new number there. The old copy writes only the document.",
     "The column is not empty. But it has the old number.",
     "So she fills only when each copy writes both places. Then she counts the different ones.")
step("Step four: read the new place",
     "The six copies read the left place, the document. A new release “reads the column” goes over them, 18 minutes; then an error shows up on the page: the number without its first zero, 1632 960142, red; and again 18 minutes back. Then another picture: inside each copy lie both ways, “old place” and “new place”, and a small lever between them. In the database a table switches with one row: phone_from_column, f. Each copy looks at it every 5 seconds. The row gets t, and the levers go over one after the other.",
     "Step four: the program reads the column. This is the moment when people can see a fault.",
     "With a release, the way back is another release: eighteen minutes of wrong pages.",
     "So Olivia puts both ways into the program: read the old place, or read the new one.",
     "Which one? This stands outside the program, in one row of a small table: on or off.",
     "Each copy looks at this row every five seconds.",
     "The release comes first, with the switch off, so nothing changes. Later, she sets it to on.",
     "Such a switch is called a feature flag.")
step("Off after five seconds",
     "The terminal with the real output of SwitchDemo: copy 3: on after 0.4 s ... copy 2: on after 2.9 s, then off after 1.5 s ... 4.0 s. Above it the six copies with their levers. Two bars on one true scale: another release 18 minutes, the switch 5 seconds, so small that you nearly do not see it. Then both places side by side with the same number: “off is safe, because both are written”.",
     "Olivia tests it with six copies. She sets the switch to on.",
     "After three seconds, all six read the column. Then she sets it to off.",
     "After four seconds, all six read the document again. It never takes more than about five.",
     "And no number is lost, because the program still writes both places.",
     "So for some days, she watches the pages, and she can go back at any time.",
     "Such a switch also hid the phone on the profile page.")
step("An old switch with a new meaning",
     "A calm time line: 2003, 2005, 2012. Eight server cards in a row. Each has a switch with the same name. 2003: “old program, no longer used”, but the code stays in a grey box. 2012: seven cards get new code behind the switch, blue; card 8 keeps the grey box. The switch goes on: seven do the right thing, and number 8 sends one order after the other, in red. A clock: 45 minutes. A card: 460 million dollars. Below: “Source: order of the SEC, 2013”.",
     "A switch also has a price. When nobody needs it any more, somebody must take it out.",
     "In 2012, the trading company Knight Capital used an old switch again, for a new program.",
     "In the past, this switch had started another program. Its code was old, but still there.",
     "The new program went to seven of eight servers. Somebody forgot the last one.",
     "On this server, the switch started the old code. It sent millions of orders in forty-five minutes.",
     "The company lost more than four hundred sixty million dollars.",
     "So give a new meaning a new name, and take old switches and their code away.")
step("Step five: take the old place away",
     "The table with the three customers. First a release: the arrow into the document gets grey, only the arrow into the column stays. Customer 43 gets a new number: the column has 960888, the document still 960777, in red, with the label “from here, no quick way back”. Then the parts run again, and the field phone goes out of each document: {\"lang\": \"en\", \"text\": \"large\"}, and the column keeps 01632 960142. Count: 0 old places.",
     "Step five begins when all copies read the column for some days, and no fault came.",
     "Now a release stops the write into the document. Here, the quick way back ends.",
     "Why? Customer forty-three gets a new number. The column has it, and the document has the old one.",
     "If she sets the switch to off now, people see the old number.",
     "So Olivia looks first: does any program still read the phone in the document?",
     "When the answer is no, she takes it out, again in parts of five thousand.",
     "The number of Edith is in one place again, and this time, it is the column.")
step("Five steps, and the way back",
     "One map with the two bridges on top and a table with five rows, each row lights up at its word: 1 add the column; way back: delete it. 2 write both; way back: the old program. 3 fill, and count; way back: nobody reads it yet. 4 read the new place, with a switch; way back: off, 5 seconds. 5 write only the new one, then take the old one away; way back: no quick one. Beside each row the two places of Edith: full or empty.",
     "All steps in one picture. One: add the new place, with a limit for the wait.",
     "Two: write both places. Three: fill the old rows, in parts, and count the different ones.",
     "Four: read the new place, behind a switch.",
     "Five: write only the new place, and take the old one away.",
     "Before the next step, all copies must be ready. So old and new always fit together.",
     "Until step four, the way back is quick. After that, it is as long as the way there.")
step("When a short stop is fine",
     "Two cards. Left: a small tool with five people, a door sign “closed from 18:00 to 18:10”, and one arrow from old to new. Right: the app with 500,000 customers, day and night, and the five steps. Then a third, small card: a new field, grey, with a note “show it after the last old copy is gone”.",
     "Do you always need five steps? No. They cost three releases, and many days.",
     "Say a tool has five users in your office. Then tell them: closed for ten minutes.",
     "Stop the program, change the table, and start the new one.",
     "No old copy runs, so nothing can go wrong between old and new.",
     "And for a new field, a switch is often enough: show it only when no old program runs.")
step("Dos and don’ts",
     "Two cards: Do and Do not, with three rows each.",
     "Do change only your own field, because you do not know all the others.",
     "Do test with an old and a new copy side by side, because each release has both.",
     "Do set a limit for the wait before each ALTER, because all readers stand behind it.",
     "Do not take a thing away in the release that stops its use, because old copies still need it.",
     "Do not fill a large table with one command, because people wait for its locks.",
     "Do not give an old name a new meaning, because an old program still uses the old one.")
step("Edith, some weeks later",
     "Edith in her armchair again. The calendar: some weeks later. She makes the letters larger. The page of her daughter: 01632 960142, in green. Behind her the letter of step 1: one word is changed, and the line with the number is there. Then her row: the document {\"lang\": \"en\", \"text\": \"large\"} and the column phone: 01632 960142. Your turn: an editor with the three words load, change, save, and a magnifying glass on them.",
     "When the last old copy was gone, Edith saved the number one more time.",
     "Since then, she made the letters larger, and the number moved to a new place.",
     "Some weeks later, she opens the page. The number of her daughter is there.",
     "Now it is your turn. Search your code for a place that loads a full record.",
     "Does it change one field, and save all of them? Then let it write only this one field.")

story = {
 "slug": "enc-03", "lesson": "enc-03", "title": "Old and new programs on the same data", "style": 2,
 "claim": "An old program that writes a full record back deletes each field that it does not know. So change only your own field, and move data in steps that fit the old and the new program.",
 "idea": "Edith saves the telephone number of her daughter, and it goes away two times. Olivia finds the cause: the settings page reads the full document, knows two of its three fields, and writes two back. She repeats it with one small program, and counts how many numbers go in a rolling update. Two cures: change only your own field, or keep what you do not know. Then the phone gets a column of its own, while the app stays open. A city with two bridges shows the way one time, in steps 12 to 14. Then come five steps: add, write both, fill and count, read behind a switch, take away. On the way, an ALTER of one millisecond stops all pages for seven seconds, and a limit helps.",
 "map": [["The phone in the document", "The old bridge"], ["The column phone", "The new bridge beside it"], ["Old and new copies of the program", "Cars with old and new maps"], ["The switch", "The sign that sends the cars back"], ["Take the phone out of the document", "Take the old bridge away, last"]],
 "limits": [
  "A car uses one bridge. In the steps two to four, each change must go into both places, or one of them is old.",
  "Names, numbers and times of Edith are invented. The numbers begin with 01632 960: in Britain, they are kept for films and examples.",
  "Ten days between two releases, three minutes for each copy and five seconds for the question are examples. The eighteen minutes are 6 x 3.",
  "The six copies of step 7 are a program with a dice: each change goes to one of six copies by chance. Real load balancers often send one person to the same copy for some time.",
  "The times are from PostgreSQL 18.7 in Docker on a Mac, with 1 GB of memory: 500,000 customers, a table of 50 MB. The test with ten million customers has 1,002 MB.",
  "With 500,000 customers, one statement fills the column in 0.5 to 0.6 s, and the slowest save waited 0.3 to 0.5 s. So the trap is small for a small table, and large for a large one.",
  "Version 2 of the library Jackson stops with an error at an unknown field. Many programs switch this check off, and in version 3, it is off from the start.",
  "After the limit of two seconds, a page can still wait up to two seconds. A shorter limit is possible, and then you need more tries.",
  "In step 21, the number without its first zero is an example of a fault. In the lab, nobody made it.",
  "The story of Knight Capital is from the order of the SEC, release 34-70694. The order also names other causes.",
  "The data of step 23 can be copied back from the column. Then the way back is the same five steps in the other direction."],
 "poster": "1.9", "say": {"ALTER TABLE": "alter table", "ALTER": "alter", "SQL": "sequel", "2012": "twenty twelve"}, "fine": ["trading", "rolling"],
 "view": {"open": [1], "analogy": [12, 14], "back": [4, 7], "job": [3, 5, 8, 15, 17, 22], "where": [2, 25], "when": [26], "dos": [27],
  "hard": {"why the field goes": [3, 4, 5], "two programs at one time": [6, 7], "only your field": [8, 9, 10], "the new column and the line": [15, 16, 17], "write both, fill, count": [18, 19, 20], "the switch": [21, 22, 23], "the end of the old place": [24]}},
 "steps": S}
F = ROOT / "videos/films/enc-03"
F.mkdir(parents=True, exist_ok=True)
(F / "story.json").write_text(json.dumps(story, ensure_ascii=False, indent=1) + "\n")
(F / "commands.txt").write_text("""./gradlew -q :flow:demo -Pmain=sfz.enc.l03.demo.SaveDemo -Pargs="old"

./gradlew -q :flow:demo -Pmain=sfz.enc.l03.demo.CopiesDemo

UPDATE customers SET settings = jsonb_set(settings, '{text}', '"large"') WHERE id = 42;

./gradlew -q :flow:demo -Pmain=sfz.enc.l03.demo.CopiesDemo -Pargs="keep"

ALTER TABLE customers ADD COLUMN phone text;

SET lock_timeout = '2s';

SELECT count(*) AS different FROM customers WHERE phone IS DISTINCT FROM settings->>'phone';

UPDATE switches SET is_on = true WHERE name = 'phone_from_column';

./gradlew -q :flow:demo -Pmain=sfz.enc.l03.demo.SwitchDemo
""")
print(len(S), "steps,", sum(len(l.split()) for s in S for l in s["lines"]), "words")
