#!/usr/bin/env python3
"""The script of the film of sql-09, "One coffee, two payments". Run: python3 brief/gen/sql09_film.py
It writes videos/films/sql-09/story.json. Each output that the film shows is in brief/runs/sql-09/film.log: payment messages as documents in PostgreSQL 18, and two workers at the same moment."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
S = []
def step(title, picture, *lines, **k): S.append({"title": title, "picture": picture, **k, "lines": list(lines)})

step("One coffee, two payments",
     "Daniel at the counter of a café, with a phone: two payments for coffee, 4.50 and 4.50, together 9.00. Behind the scene: one shelf with one place and the label 77. Two clerks stand before it at the same moment, and each one puts a cup on it. Two cups, in red. At the title, the place has a frame for one cup only, in green, and the second clerk reads “is there already”.",
     "Daniel buys a coffee, and he pays with his phone. It costs four euros fifty.",
     "But the app shows two payments. He pays nine euros, and he drinks one coffee.",
     "The card company sent one message two times, because the first answer got lost.",
     "The program looks first if it knows a message. Two workers looked at the same moment.",
     "Both saw nothing, so both wrote the payment.",
     "The topic is one safe step in a database: insert, or do nothing.",
     "In this video, you store a message as a document, and you let the database stop the second one.",
     open={"problem": "One payment message comes two times, within some milliseconds. Two workers look, both see nothing, and the customer pays two times.",
           "topic": "One safe step in the database", "promise": "You store a message as a document, you find it among a million, and you make “insert or do nothing” one step."})
step("The check is there",
     "Max, a round portrait. The table: two rows with the same uid 77, 450 and 450. Beside it, two lines of code: 1. look for 77, 2. if nothing is there, write.",
     "Max is a developer at Fernpay, the payment app. He finds two rows with the number seventy-seven.",
     "He looks at the code. First, it searches for the number. Only if nothing is there, it writes.",
     "So the check is there, and each test is green. In the test, one message comes after the other.",
     "How can two rows pass this check?")
step("Two doors, one list",
     "A party in a house with two doors. At each door stands a doorman. Between them lies one guest list. A guest comes: the doorman looks at the list, the name is not there, he writes it, and the guest goes in.",
     "Think of a party in a house with two doors. At each door stands a doorman.",
     "Each invitation is good for one person. Both doormen share one list with the numbers that are in.",
     "Guest seventy-seven comes. The doorman looks at the list, writes the number, and opens the door.",
     "Later, somebody comes with a copy. The number is on the list, so the door stays closed.")
step("At the same moment",
     "The same house. Two people with the number 77 come to both doors at the same moment. Both doormen look: not on the list. Both write. Two people are inside. Then the cure: the list has one line for each number, and a second name does not fit.",
     "But now both people come at the same moment, one at each door.",
     "Both doormen look at the list. Seventy-seven is not there. Both write it, and both open the door.",
     "Nobody made a mistake. But between the look and the pen, the list changed.",
     "What if the list has only one line for each number? Then the second pen finds no place.")
step("A message is a document",
     "A message in JSON: uid 77, amount 450, and one month later a new part: risk with score 91. A table with fixed columns needs a change each time. A column of the type jsonb takes the message as it is.",
     "Look at such a message. It is a document: names with values, such as amount, four hundred fifty.",
     "The amount is in cents. Next month, the company adds a new part, the risk of the payment.",
     "A table with fixed columns needs a change for each new part.",
     "So Max stores the document as it is, in one column. In PostgreSQL, its type is jsonb.")
step("Open it with an arrow",
     "body -> 'risk' gives {\"score\": 91}. body -> 'risk' ->> 'score' gives 91 as text. Then: as text, '91' is larger than '100'. As numbers, it is not.",
     "How does he get one value out? With an arrow.",
     "The short arrow opens a part, such as risk. The long arrow takes the last value out, as text.",
     "Text is not a number. As text, ninety-one is larger than one hundred: nine comes after one.",
     "So first make a number of it, and then compare.")
step("Find it among a million",
     "An inbox with 1,000,000 documents. The question: which ones have repeat: true? Without an index: all are read, 13,794 blocks. An index like at the end of a book: a word, and the pages. With it: 507 blocks, 500 documents.",
     "How many messages come two times? The card company marks them in the document.",
     "The inbox has one million documents. Without an index, the database opens each one.",
     "You know the index at the end of a book: a word, and the pages where it stands.",
     "PostgreSQL has such an index for documents, called GIN: a field, and the rows that have it.",
     "Now the database opens only five hundred documents, and these are the ones that Max wants.")
step("Look, then write",
     "One console. SELECT count: 0. INSERT. SELECT count: 1. All green.",
     "Back to the two payments. Max plays one worker, step by step.",
     "He looks for seventy-seven: zero rows. He writes it. He looks again: one row.",
     "If the message comes again now, the check stops it. This is what the test sees.")
step("Two workers",
     "Two columns with a time line. A looks at 0.0 s: 0. B looks at 0.1 s: 0. A writes at 0.3 s. B writes at 0.4 s. The table: two rows with 77, 900 cents.",
     "In production, two workers take the messages. So Max starts two, one tenth of a second apart.",
     "The first worker looks, and it sees zero rows. The second one looks, and it sees zero too.",
     "Then the first one writes, and the second one writes as well.",
     "Two rows, nine hundred cents. This is the coffee of Daniel.")
step("The gap",
     "A time line: look, gap, write. A second look falls into the gap. Shorter code makes the gap smaller, and never zero. Two computers with two locks: they do not see each other.",
     "Between the two steps is a gap. What you saw can be old when you write.",
     "Quicker code makes this gap smaller, but never zero.",
     "And a lock in the program does not help, because the two workers are on two computers.",
     "So who sees both? Only the database.")
step("One line for each number",
     "The table messages with a rule: uid PRIMARY KEY. First INSERT: 1 row. Second INSERT: ERROR: duplicate key.",
     "So the rule must be in the database: each number can be there only one time.",
     "For this, the number becomes the primary key of the table. You know it: a primary key is unique.",
     "Max writes the message two times. The second time, he gets an error, and the table has one row.",
     "Daniel is safe now. But an error is a bad answer for something that is normal.")
step("Insert, or do nothing",
     "INSERT ... ON CONFLICT (uid) DO NOTHING. The answer: INSERT 0 0: zero rows, no error.",
     "PostgreSQL has better words for this: on conflict, do nothing.",
     "Max sends the same message again. No error comes. The answer says: zero rows.",
     "With zero rows, the program knows: this message was here before. It can say thank you, and stop.",
     "With one row, it saves the number and the payment together: both, or none of them.",
     "Look and write are one step now, and no gap is between them.")
step("Two workers again",
     "Two columns. A inserts and does not finish yet. B inserts the same number: it waits one second. A finishes. B gets: 0 rows. The table: one row.",
     "Does it hold with two workers? The first one writes, and it does not finish at once.",
     "The second one writes the same number. Now it does not get an answer. It waits.",
     "When the first one has finished, the second one gets its answer: zero rows.",
     "One row, one payment. The database put the two workers in a line.")
step("News for the same payment",
     "Two messages for 77: open, then paid. INSERT ... ON CONFLICT (uid) DO UPDATE. The row goes from open to paid.",
     "Now a new case. Here, seventy-seven is the number of the payment, and two messages have it.",
     "The second message is no copy. It has news: first a payment is open, and then paid.",
     "Then do nothing is wrong, because the news gets lost.",
     "So Max writes: on conflict, do update. A new number is inserted, and a known one is changed.",
     "People call this an upsert: update and insert in one step.")
step("Only forward",
     "The messages come in the wrong order: paid, then open. Without a condition, the row goes back to open, in clay. With WHERE status = 'open': 0 rows, the row stays paid.",
     "But messages can come in the wrong order. First paid, and then a late open.",
     "Then a simple update turns the payment back, and a paid coffee looks unpaid.",
     "So the update gets a condition: only if the old status is still open.",
     "Max sends the late message. Zero rows are changed, and the payment stays paid.")
step("One job, three changes",
     "A table with the total of each shop. Source: the sales. Blue Cafe: 450 must become 1,350: update. Corner Bikes: new: insert. Old Shop: no sales: delete. Book Corner: right, no change. One statement: MERGE 3.",
     "Each night, another job makes a table right: the total of each shop.",
     "One total is old, one shop is new, and one shop has no sales any more.",
     "So the job must update one row, insert one row, and delete one row.",
     "The command MERGE does this in one statement. It has one rule for each case.",
     "A total that is right already stays as it is.")
step("Not for two at once",
     "Two workers with MERGE and the same new number. A: 1 row. B: ERROR: duplicate key. Then two cards: ON CONFLICT for messages, MERGE for one job alone.",
     "Can MERGE also stop the second coffee? Max tries it with two workers.",
     "Both see a new number, so both want to insert. The second one gets an error.",
     "So MERGE is for one job that works alone.",
     "And for messages that can come at the same moment, use on conflict.")
step("Both ways on one time line",
     "Two time lines. Above: look, look, write, write: two rows, clay. Below: one step, wait, 0 rows: one row, green.",
     "Look at both ways on one time line.",
     "Before: look and look, then write and write. Two rows.",
     "After: one worker writes. The other one waits, and gets zero rows.",
     "The work is the same. Only the place of the decision is new: the database.")
step("When is looking first enough?",
     "Three rows: one worker alone: fine. A form that tells a name is taken: fine as a hint, but the rule stays in the table. Money, orders, tickets: one step.",
     "Is it always wrong to look first? No. If only one worker writes, and nobody else, it is enough.",
     "It is also good as a hint: this name is taken. But the rule in the table must stay.",
     "For money, orders and tickets, let the database decide in one step.")
step("Dos and don’ts",
     "Two cards: Do and Do not, with three rows each.",
     "Do give each message a number from the sender, because then you know a copy.",
     "Do make this number unique in the table, because only the database sees all workers.",
     "Do look at the number of changed rows, because zero means a copy, or a message that came too late.",
     "Do not look first and then write, because another worker can write between the two.",
     "Do not let a late message turn a status back, because messages can come in the wrong order.",
     "And do not compare numbers as text, because nine is larger than seventy there.")
step("One coffee, and your turn",
     "Daniel at the counter. One payment: 4.50. Your turn: search your code for a find that is followed by a save. Question: is a unique rule in the table?",
     "Daniel buys a coffee again. The message comes two times, and the app shows one payment.",
     "Now it is your turn. Search your code for a place that looks first, and then writes.",
     "Then open the table, and ask: which rule stops the second one?")

story = {
 "slug": "sql-09", "lesson": "sql-09", "title": "One safe step in the database", "style": 2,
 "claim": "A look before a write can be out of date. So let a unique rule decide, in one step: insert, or do nothing.",
 "idea": "One payment message comes two times, and two workers look at the same moment. Two doormen with one list show one time, in steps 3 and 4, a check that two people pass. Then the film stores the message as a document, opens it, and finds it among a million. Two workers show the gap between look and write. A unique rule closes it, ON CONFLICT makes it friendly, a condition lets a status go only forward, and MERGE gets its own place.",
 "map": [["The two workers", "The two doormen"], ["The table", "The list"], ["The same message two times", "Two people with the same invitation"], ["The unique rule", "A list with one line for each number"]],
 "limits": [
  "Two doormen can talk to each other. Two workers on two computers cannot, and only the database sees both.",
  "The times of steps 9 and 13 are made long on purpose, with a pause of some tenths of a second. In real life, the gap has some milliseconds.",
  "The inbox with one million documents is made for this lesson: 500 of them have the field repeat. All outputs are real runs in PostgreSQL 18 on Linux.",
  "A unique rule protects the table. If the program also calls another company, this call needs its own protection, for example a number for each request.",
  "The names, the shops and the amounts are invented."],
 "poster": "1.9", "say": {}, "fine": [],
 "view": {"open": [1], "analogy": [3, 4], "back": [5], "job": [8, 9, 13, 16], "where": [2, 19], "when": [19], "dos": [20],
  "hard": {"a message as a document": [5, 6, 7], "look, then write": [8, 9, 10], "one step": [11, 12, 13], "news for the same row": [14, 15], "one job, three changes": [16, 17]}},
 "steps": S}
(ROOT / "videos/films/sql-09").mkdir(parents=True, exist_ok=True)
(ROOT / "videos/films/sql-09/story.json").write_text(json.dumps(story, ensure_ascii=False, indent=1) + "\n")
