#!/usr/bin/env python3
"""The script of the film of sql-08, "The payment that is on no page". Run: python3 brief/gen/sql08_film.py
It writes videos/films/sql-08/story.json. Each output that the film shows is in brief/runs/sql-08/film.log: a list of 60 payments of one person, and a list of one million payments, in PostgreSQL 18."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
S = []
def step(title, picture, *lines, **k): S.append({"title": title, "picture": picture, **k, "lines": list(lines)})

step("The payment that is on no page",
     "Miriam in the waiting room of a doctor, with a phone. On the phone: the payments, page 1, page 2, page 3, and no payment to the doctor. Behind the scene: an escalator from the side, with numbered steps. A person counts 20 steps. A step at the top disappears, all numbers move, and one step slips past in red. At the title, a hand holds one step with a name, and the next steps follow in green.",
     "Miriam is at the doctor. She paid already, and the reception asks for the proof.",
     "She opens her payments in the app, page by page, up to the end. This payment is on no page.",
     "But each page looks complete. No page has a gap, and no error comes.",
     "The app counts the rows to find the next page.",
     "While she reads, one row leaves the list, and all numbers move. So the app jumps over one payment.",
     "The topic is pages of a long list: how to cut them, and how to lose no row.",
     "In this video, you remember a row, and not a number, and you see why a high page is slow.",
     open={"problem": "A payment is in the table, but on no page of the app. Each page looks complete, and no error comes.",
           "topic": "Pages of a long list", "promise": "You cut a long list into pages and lose no row, you see why a high page is slow, and you get the three largest payments of each shop."})
step("It is in the table",
     "Emma, a round portrait. The table: id 40, Doctor, 40 euros, 13 March. Three pages on the phone: 20 rows, 20 rows, 19 rows. The doctor is on none of them. On the list now: row 20.",
     "Emma is a developer at Fernpay, the payment app. She looks into the table of the payments.",
     "The payment is there: number forty, to the doctor, for forty euros.",
     "She opens the same list now. The doctor is there, as the last row of page one.",
     "So the fault is there only sometimes. What was different for Miriam?")
step("A line at the bakery",
     "A line of people at a bakery. A helper asks the first 20 for their order, and goes to the kitchen. The helper comes back, counts 20 heads from the front, and starts at number 21.",
     "Think of a long line at a bakery. A helper asks the first twenty people what they want.",
     "The helper brings this to the kitchen, and comes back for the next twenty.",
     "To find the place, the helper counts twenty heads from the front, and asks number twenty-one.",
     "This works as long as the line stands still.")
step("One person goes home",
     "The same line. Number 5 goes home. All others move up by one. The old number 21 is number 20 now. The helper counts 20 heads, and jumps over this person. Then the cure: the helper remembers the last person, a woman with a green hat, and asks the next one.",
     "But while the helper is in the kitchen, number five goes home, and all others move up.",
     "The old number twenty-one is number twenty now.",
     "The helper counts twenty heads, and starts after this person. So nobody asks this person at all.",
     "A better way: remember the last person, the one with the green hat. Then ask the next one.")
step("How an app cuts a list",
     "A list of 60 rows, sorted by time, the newest first. ORDER BY. LIMIT 20: a frame around rows 1 to 20. OFFSET 20: the frame is at 21 to 40. Page 3: OFFSET 40.",
     "Back to the app. Miriam has sixty payments, and the newest one is at the top.",
     "A phone shows twenty at a time. In SQL, the word LIMIT says how many rows you want.",
     "The word OFFSET says how many rows the database skips first.",
     "Page one skips nothing. Page two skips twenty, and page three skips forty.",
     "So the app needs only the number of the page. It looks simple, and it is in many apps.")
step("One row leaves the list",
     "Page 1: rows 1 to 20. The hotel, row 6, disappears: a payment that was cancelled. All rows move up. The doctor was row 21, and is row 20 now. Page 2 with OFFSET 20 starts at the payment after the doctor: Shop 4.",
     "Miriam reads page one. The doctor is row twenty-one, the first row of page two.",
     "At this moment, a hotel cancels a payment. Its row is on page one, and it leaves the list.",
     "All rows below it move up by one. The doctor is row twenty now.",
     "Miriam opens page two. The database skips twenty rows, and the doctor is one of them.",
     "Page one is already on her phone, without the doctor. So she never sees this row.")
step("One row comes two times",
     "The other direction: a new payment at the top. All rows move down by one. The pharmacy, the last row of page 1, is the first row of page 2 too.",
     "The other direction is a problem too. A new payment comes, and it goes to the top.",
     "Now all rows move down by one. The pharmacy was the last row of page one.",
     "On page two, it is there again, as the first row.",
     "On a phone, this is only ugly. For a program that adds up money, it is an error.")
step("Remember the row",
     "A number: “row 20” with a cross, because it moves. A row: “13 March, 8:00, number 41” with a tick. The next question: give me 20 rows after this one.",
     "So a position, such as row twenty, is a bad place, because it moves. What is a good one?",
     "The row itself. Its time and its payment number stay the same when another row leaves.",
     "So the app remembers the last row that it showed: the pharmacy, number forty-one.",
     "Then it asks: give me twenty rows after this one.",
     "This remembered row is called a cursor. It is the person with the green hat.")
step("The question in SQL",
     "The terminal: SELECT id, text FROM payments WHERE (paid_at, id) < ('2026-03-13 08:00', 41) ORDER BY paid_at DESC, id DESC LIMIT 20. The result: 40 Doctor, 39 Shop 4, 38 Shop 3.",
     "In SQL, the question has no OFFSET. It has the time and the number of the last row.",
     "The list goes from new to old. So the next rows are older, and the sign is: smaller than.",
     "Emma cancels the hotel again, and then she asks for page two.",
     "The first row is the doctor. Nothing is lost.",
     "And a new payment at the top changes nothing here, because nobody counts from the top.")
step("Why the time is not enough",
     "Two rows with the same second: Pharmacy 41 and Doctor 40, both 13 March 8:00. Only the time: both are out, page 2 starts at 39. Time and number: 40 comes.",
     "Why does Emma need the number too? Is the time not enough?",
     "Look at the pharmacy and the doctor. Both payments have the same second.",
     "With the time alone, the database gives only older rows. So the doctor is lost again.",
     "With both, it first compares the time. Only when the time is equal, it compares the number.",
     "The number is different for each row. So each row has one clear place.")
step("What does it cost to skip?",
     "The list of all payments: 1,000,000 rows. Page 1 reads 20 rows. Page 50 reads 1,000. Page 5,000 reads 100,000 and gives 20.",
     "To count has a second problem. The support team has a list of all payments: one million rows.",
     "Emma opens page five thousand. The database must skip nearly one hundred thousand rows.",
     "But it cannot jump over them. It reads each one, counts it, and throws it away.",
     "So it reads one hundred thousand rows to show twenty.")
step("Emma measures it",
     "Bars: page 1: 0.04 ms, page 50: 0.2 ms, page 5,000: 11 ms. All other numbers the same: 20 rows each.",
     "Emma measures three pages. Each one gives twenty rows.",
     "Page one takes zero point zero four milliseconds.",
     "Page fifty takes zero point two.",
     "Page five thousand takes eleven milliseconds. This is more than two hundred times as long.",
     "For one person, this is still quick. But a program that reads all pages pays this price each time.")
step("All pages together",
     "A staircase: page 1 reads 20, page 2 reads 40, page 3 reads 60 ... page 500 reads 10,000. The sum: 2,505,000 rows read to show 10,000.",
     "A nightly program copies five hundred pages, one after the other.",
     "For page one, the database reads twenty rows, for page two, forty, and for page three, sixty.",
     "For page five hundred, it reads ten thousand.",
     "Together, this is two and a half million rows, to show ten thousand.",
     "With a cursor, it reads ten thousand rows for the same work.")
step("An index knows the order",
     "An index as a sorted list with a way down: three levels. Question with a cursor: one way down to (21 January, 900021), then 20 rows along. Question with a number: no sign says “I am number 100,000”.",
     "Why can the database not jump? It has an index, a sorted list with a quick way to each value.",
     "Ask an index: where is the twenty-first of January? It goes down to this place in a few steps.",
     "But no entry says: I am row one hundred thousand. An index knows the order, but no positions.",
     "A cursor is a value. So the database goes down one time, and then it reads twenty rows.")
step("Page five thousand in no time",
     "Bars on one scale: OFFSET 11 ms, cursor 0.08 ms. Rows read: 100,000 and 20. Condition: the index has the same two columns, time and number.",
     "Emma measures page five thousand again, now with the cursor.",
     "It takes about zero point one milliseconds, and it reads twenty rows.",
     "So it takes about as long as page one, and each later page does too.",
     "For this, the index needs the same two columns as the order of the list: the time, and the number.")
step("The price",
     "A row of buttons: 1, 2, 3 ... 312: with a cross. Two buttons: back, next: with a tick. A search field.",
     "A cursor has a price. The app cannot jump to page three hundred and twelve.",
     "It can only go on, or go back, from a row that it knows.",
     "But who wants page three hundred and twelve? People scroll on, or they search.",
     "For a list with a search field and the word more, a cursor is enough.")
step("Three rows for each shop",
     "A new wish: the three largest payments of each of 2,500 shops. Way 1: read all, sort all, keep three. Way 2: for each shop go into the index and take three.",
     "The same idea helps with another question: show the three largest payments of each shop.",
     "Fernpay has two thousand five hundred shops. One way: read and sort all, and keep three for each.",
     "The second way: take one shop, go into an index, and take three rows. Then take the next shop.",
     "The word for this in SQL is LATERAL: ask this small question again for each shop.",
     "For this, the index has the shop first, and then the amount.")
step("It needs the right index",
     "Three bars on one scale: read and sort all: 610 ms. LATERAL with the index: 18 ms. LATERAL with no index: 2,500 times 28 ms = 70 seconds, a bar that leaves the picture.",
     "Emma measures both. To read and sort all takes about six hundred milliseconds.",
     "With the small question and the index, it takes about eighteen.",
     "But with no index, each small question reads the whole table, in twenty-eight milliseconds.",
     "For two thousand five hundred shops, this is seventy seconds. So first look if the index is there.")
step("Count, or remember",
     "Two columns. Count (OFFSET): a row can be lost or come two times; a later page is slower; you can jump to a page. Remember (cursor): no row is lost; each page is quick; only back and next.",
     "Look at both ways side by side.",
     "When you count, a row can be lost, or it can come two times.",
     "And each later page is slower than the one before.",
     "When you remember the last row, each row that stays in the list comes one time.",
     "And each page takes about the same time.")
step("When is counting fine?",
     "Three rows: a list of 200 rows that nobody changes: fine. A table with page numbers for a person who only looks: fine for the first pages. An export, a feed, money: cursor.",
     "Is OFFSET always wrong? No. For a short list that nobody changes, it is simple and right.",
     "It is also fine for the first pages of a list, when a lost row does no harm.",
     "But for money, for a copy of all data, or for a list that grows all day, use a cursor.")
step("Dos and don’ts",
     "Two cards: Do and Do not, with three rows each.",
     "Do sort by the time and the number, because then each row has one clear place.",
     "Do send the last row with the next question, because its values do not move.",
     "Do make an index in the order of the list, because then each page is one short way.",
     "Do not count rows in a list that changes, because you can lose one with no error.",
     "Do not compare only the time, because two rows can have the same second.",
     "And do not test with a list that stands still, because there both ways look right.")
step("The proof, and your turn",
     "Miriam shows the phone at the reception: page 2, first row: Doctor, 40 euros. Your turn: search OFFSET or page= in one app, open a very high page, look at the time.",
     "The new version is live. A hotel cancels a payment, and Miriam opens page two.",
     "The first row is the doctor, and the reception sees the proof.",
     "Now it is your turn. Search for the word OFFSET in a program of your own.",
     "Then ask two questions: can this list move, and how slow is its last page?")

story = {
 "slug": "sql-08", "lesson": "sql-08", "title": "Pages of a long list", "style": 2,
 "claim": "Do not count the rows that you skip, because the list moves. Remember the last row, and go on after it.",
 "idea": "A payment is in the table, and on no page of the app. The line at a bakery shows one time, in steps 3 and 4, how counting fails when one person goes home, and how a green hat helps. Then the film shows LIMIT and OFFSET, a row that leaves and a row that comes, the cursor with time and number, and the cost to skip: 100,000 rows read to show 20. At the end, the same idea gives the three largest payments of each shop, with LATERAL and the right index.",
 "map": [["The list of payments", "The line of people"], ["OFFSET 20", "Count twenty heads from the front"], ["The cursor", "The person with the green hat"], ["A row that leaves", "A person who goes home"]],
 "limits": [
  "In a line, the person who was forgotten can call out. A row that is on no page says nothing.",
  "The list of Miriam has 60 payments, and the list of the support team has 1,000,000. Both are made for this lesson, and all outputs are real runs in PostgreSQL 18 on Linux.",
  "The times are from a computer with all data in memory. With data on a disk, a high page is much slower.",
  "The 70 seconds of step 18 are calculated: 2,500 times 28 milliseconds, measured with 20 shops.",
  "A cursor does not show a row that gets a new time and moves behind the reader. It also keeps its place when the remembered row is deleted.",
  "The names, the hotel and the bakery are invented."],
 "poster": "1.9", "say": {"OFFSET": "offset"}, "fine": [],
 "view": {"open": [1], "analogy": [3, 4], "back": [8], "job": [9, 12, 15, 18], "where": [2, 20], "when": [20], "dos": [21],
  "hard": {"a list that moves": [5, 6, 7], "remember the row": [8, 9, 10], "the cost to skip": [11, 12, 13], "the index": [14, 15, 16], "three rows for each shop": [17, 18]}},
 "steps": S}
(ROOT / "videos/films/sql-08").mkdir(parents=True, exist_ok=True)
(ROOT / "videos/films/sql-08/story.json").write_text(json.dumps(story, ensure_ascii=False, indent=1) + "\n")
