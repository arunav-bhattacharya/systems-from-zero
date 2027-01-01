# The record and its copies: storyboard

**Claim:** One place holds the record of a fact. Each other place is a copy that you can throw away and build again.

**The idea:** Adam sees 520 dollars on the page of his app, and 480 in the report of the same day. Yesterday, a developer typed the right sum over the wrong one. A birth certificate and its photocopies show one time, in steps 3 and 4, why a pen does not repair a copy. Then the film builds a very small Fernpay: one file with one line for each payment, a key, an index for quick questions, a kept sum for the page, and a message for each payment. One message gets lost. The question “if I delete it, can I get it back?” shows which place is the record. Nina plays the repair by hand, and it fails at the next lost message. Then she builds the page again from the first line, lets it count lines and not messages, and lets it look by itself each minute. At the end, page and report agree, and the next lost message does no harm.

| Real thing | In the story |
|---|---|
| The file payments.txt, the record | The book at the town office |
| The index, the page, the report | The photocopies |
| The rebuild | A new photocopy from the book |
| The sum typed by hand | A correction with a pen |

## Where the comparison stops

1. A photocopy does not change when nothing new happens. A sales page must follow the record all day, and so it can miss something.
2. Adam, Rosa, Nina, Fernpay and all amounts are an example. The day was played with real programs on one Mac: a payment program and a page program that send messages over the network card of the same computer.
3. In real life, one page of Fernpay has many more parts, for example cards, banks and taxes. A line then has more fields, for example a time.
4. A new version of a program is only one reason for a lost message. A full computer, a cut line or a fault in the code do the same. Many teams start the new version beside the old one, so that the gap is very short. It can still come.
5. Yesterday and today, the cause was the same: a new version of the page program while the shop was open.
6. A message can also arrive while its answer gets lost. Then the payment program sends it again, and a page that counts messages adds it two times. A page that counts lines does not.
7. In step 5, each day gets a new file. So “Sales today” is the sum of one file, and a line needs no date. The page adds the lines of the file of this day.
8. In step 7, “in memory” and “on the disk” is the full difference that you need here. The system can keep the last lines in memory for some seconds before they are on the disk. This is the gap of the last two sentences.
9. In step 8, the last line is the worst case. For a line in the middle, the program reads half of the file. Measured: 35 to 37 ms in five runs, and about 40 is for the head.
10. In step 9, two hundred questions in a second are an example. Here, one program answers one question after the other. Ten programs at the same time can do more, but each scan is still wasted work.
11. In step 10, a character in this file is one byte. With letters such as é, a program counts the bytes.
12. In step 11, the index is so large because our lines are short, and the key is their longest part. With longer lines, an index is small beside its file. And the file was already in the memory of the Mac, because the program had just read it. A first read from the disk takes longer. Measured: 9 to 10 ms for 10,000 payments, and 102 to 109 ms to build the index.
13. In step 12, the index is saved in a file. An index that is only in memory is gone after a stop, and the program builds it again at the start.
14. In step 13, an index from shop to lines also helps. But then the program still adds all lines of this shop each time.
15. In step 15, the three tries in one second are a choice of Fernpay. In the test, all three got no answer.
16. In step 17, the record wins against its copies. This does not mean that it is always true: if somebody typed a wrong amount at the counter, then the record is wrong too. Then a new line corrects it, and the copies follow.
17. In step 19, the sums of the rebuild are right only if the record is complete and keeps its order.
18. In step 20, 0.135 seconds for one day are measured (130 to 137 ms in five runs). A year is calculated: 365 x 0.135 = about 50 seconds.
19. In step 21, the program must read only full lines. A line that the payment program is still writing has no end yet, so the program leaves it for the next look.
20. In step 22, one minute is a choice. The clock of the test was two seconds.
21. In step 23, the sums are from the box of the page. The same test with two real programs began with pay-1 only, so its sums are others: page 570, record 500.
22. In step 24, the table with 550 and 570 is an example. The page shows a small check program that runs.
23. In step 25, both books are right for their own fact. If they do not agree, a person looks for the reason: for example, a payment that is still on its way to the bank.
24. In step 26, a database writes the row and its index in one step that is complete or not there at all. Later videos show how.
25. All tests ran on one Mac (Apple M2 Max, macOS 27.0.1, JDK 25), 1 January 2027.

## Steps

| Step | Title | View | About |
|---|---|---|---|
| 1 | Two sums for one day |  | 33 s |
| 2 | Three programs |  | 38 s |
| 3 | The book at the town office |  | 41 s |
| 4 | A copy that must follow |  | 29 s |
| 5 | One line for each payment |  | 40 s |
| 6 | Two payments of twenty dollars |  | 24 s |
| 7 | Stop the program |  | 41 s |
| 8 | Read from the top |  | 36 s |
| 9 | Two hundred questions |  | 20 s |
| 10 | Where does the line begin? |  | 41 s |
| 11 | A thousand in one millisecond |  | 18 s |
| 12 | Two writes |  | 23 s |
| 13 | Keep the sum |  | 35 s |
| 14 | A message for each payment |  | 26 s |
| 15 | A message gets lost |  | 36 s |
| 16 | Can I get it back? |  | 35 s |
| 17 | The record and its copies |  | 28 s |
| 18 | The pen again |  | 31 s |
| 19 | Throw it away, and read again |  | 35 s |
| 20 | The old sums stay until the end |  | 25 s |
| 21 | A payment in the middle |  | 34 s |
| 22 | The next lost message |  | 33 s |
| 23 | First the record |  | 30 s |
| 24 | Who sees it first? |  | 30 s |
| 25 | One map |  | 34 s |
| 26 | When the record is enough |  | 32 s |
| 27 | Dos and don’ts |  | 27 s |
| 28 | Adam again, and your turn |  | 35 s |

Total: about 14:51.

### 1. Two sums for one day

**Picture:** Adam behind the counter of his hardware shop, a phone in his hand. Beside him the phone, large: the app Fernpay, page “Sales today”, $520. At the third sentence, a paper “Report of the day” with $480 slides in beside it, and a red mark “not equal” comes between the two. At the fourth, the page of yesterday, small: a hand types the right sum over the wrong one (no amounts here, only a pen sign). At the fifth, $520 gets a red frame. Behind the scene: a tree with one trunk and three branches. The trunk has the label “payments”. The branches are “index”, “sales page” and “report”. A fruit on the branch “sales page” says 520, red. At the last sentence, the red fruit falls off, and a new one grows out of the trunk: 480, green. Expected: “Sales: $480”. Wrong: “Sales: $520”.

1. Adam has a hardware shop. His customers pay with an app, and its name is Fernpay.
2. In the evening, he opens the page Sales today. It says five hundred and twenty dollars.
3. Then the report of the day comes. It says four hundred and eighty.
4. Yesterday, the two did not agree either. A developer typed the right sum over the wrong one.
5. Today, the page is wrong again, and no program shows an error.
6. This video shows which place holds the truth, and how to repair its copies.

### 2. Three programs

**Picture:** The name card of Nina, “developer at Fernpay”, and on her laptop the text of Adam: “40 dollars are missing”. A bank note line: “from Fernpay: $480”. Then a small book of accounts with 520 and a tax paper, the 40 between them in red. At the question, this goes away, and three programs come as three cards in a row, each at its sentence: “payment program” with a counter and a customer who waits, a small stopwatch; “page program” with the phone of Adam, “at each moment”; “report program” with a moon and a paper, “one time, in the evening”. At “report program”, two arrows go from it and from the page program to the same calendar day: 480 and 520.

1. Nina is a developer at Fernpay. Adam wrote to her team: forty dollars are missing.
2. Fernpay sends him only four hundred and eighty. He counts again, and he waits for an answer.
3. With five hundred and twenty in his books, he pays tax for money that he never got.
4. Where do the two sums come from? Three programs work here.
5. The payment program takes a payment and writes it down. A customer waits, so it must be quick.
6. The page program shows the sales of today, at each moment of the day.
7. The report program goes through all payments, one time, in the evening.

### 3. The book at the town office

**Picture:** Soft 3D. In the middle a town office with a counter and one thick open book: “your name, your birthday”. Two ways go out: to a school with a photocopy, and to a bank with a photocopy. At “one letter”, this letter on the photocopy in the bank gets red. Then a hand with a pen over this photocopy, a red cross. Then you walk from the bank to the town office, a clerk opens the book, a photocopier light goes over the page, and a new photocopy goes to the bank, green. At “the book itself”, the book has a wrong letter: the clerk corrects it first, and then two new photocopies go out. At the last sentence, one photocopy flies away and a new one comes at once; then a small flame sign at the book, and the empty stand stays empty.

1. Think of your birth certificate. The original is in a book at the town office.
2. Your school has a photocopy of it, and your bank has one too.
3. On the photocopy of the bank, one letter of your name is wrong. How do you repair it?
4. You can take a pen. Then it looks right, but now it is only your word.
5. Better, you go to the town office. They look into the book, and they make a new photocopy.
6. And if the book itself is wrong? Then they correct it first, and make all photocopies again.
7. A lost photocopy is no problem. But if the book burns, the original is gone.

### 4. A copy that must follow

**Picture:** The two worlds side by side. Left the book and its photocopies, right Fernpay: a place with a question mark “the original”, and the phone page “Sales today” as “a copy”. Lines connect book and original, photocopy and page. Over the page, the hand of the developer with a pen, red. At “never changes”, the photocopy gets a small lock “never changes”. At “all day”, small payments fall one after the other into the original, and the page counts up each time; one payment does not arrive at the page, a small red gap. Last, all goes away, and an empty desk with one blank file stays.

1. Fernpay is like this: one place has the original, and other places have only copies.
2. The page Sales today is a copy. And yesterday, the developer took a pen.
3. One thing is different. A photocopy never changes, because your birthday never changes.
4. But Adam sells all day. So the page must follow each new payment, and it can miss one.
5. How can a copy follow, and how do you repair it? For this, we build a very small Fernpay.

### 5. One line for each payment

**Picture:** An open file on a desk, its name on the tab: payments.txt. It is empty. The payment program stands on the left and writes one line at each word: “pay-1 adam 500” with a ladder, “pay-2 adam 20” with screws, “pay-3 rosa 20” with a cake (Rosa has a small bakery sign). Then the customer with the drill at the counter of Adam, 40 dollars go back to this customer. A hand goes to the line pay-1, and stops: a cross on “change an old line”. The new line “pay-4 adam -40” comes at the end, blue. At “in its order”, an arrow beside the lines from the top to the bottom, “the order of the day”, and a small pile of files, one for each day.

1. How does a program keep a payment? The smallest way is one file on the disk.
2. For each payment, the payment program writes one line at its end.
3. In the morning, Adam sells a ladder: pay one, adam, five hundred.
4. Then screws: pay two, adam, twenty. And Rosa, a baker, sells a cake: pay three, rosa, twenty.
5. In the afternoon, a customer brings back a drill from an earlier day, and gets forty dollars.
6. This is a new fact, so we change no old line. We add a new one: pay four, minus forty.
7. So the file tells all that happened, in its order. Each day gets a new file.

### 6. Two payments of twenty dollars

**Picture:** The console of Nina, “a test on her laptop”. She types grep -w 20 payments.txt; two lines come: pay-2 adam 20, pay-3 rosa 20 (`boxes.log`, box 2). Beside it a customer with a telephone and a question mark over both lines. Then the first word of each line lights up in blue: pay-1, pay-2, pay-3, pay-4, each one different. She types grep -w pay-3 payments.txt, and one line comes, a tick. At the last sentence, a small key sign comes to the blue column, with the word “key”.

1. A customer calls: did my payment of twenty dollars work?
2. Nina searches the file for twenty, and two lines come. Which one does the customer mean?
3. So the program gives each payment a name of its own, for example pay three.
4. It never gives this name to another payment. So pay three finds only one line.
5. Such a name is called a key.

### 7. Stop the program

**Picture:** Two rows, “in memory” and “on the disk”. Row one: the program as a card with a variable “payment = pay-1 adam 500” inside. A switch goes off: the program gets grey, the variable is empty. The switch goes on: “after the stop:” and nothing, red. Row two: the same program writes “pay-1 adam 500” into a file on a disk. Off, on: the line is still there, green. Both are the real lines of `boxes.log`, box 2. At “durable”, this word comes under row two, blue. Then a plug is pulled out just after a write: the last line of the file flickers, a question mark. Last, a small film card with the title “Saved, but not on the disk”.

1. A program can stop at any moment: for a new version, or because of a fault.
2. First, Nina keeps pay one only in a variable. A variable is in the memory of the computer.
3. She stops the program and starts it again. The variable is empty, and the payment is gone.
4. Now it writes the line into the file on the disk. Stop, start: the line is still there.
5. Data that is still there after a stop is called durable.
6. One gap is left: if the power fails just after the write, the last lines can still be lost.
7. A later video closes this gap. Its title is: Saved, but not on the disk.

### 8. Read from the top

**Picture:** The file with its four lines. A reading mark goes down: pay-1 no, pay-2 no, pay-3 no, pay-4 yes, tick; a counter “lines read: 4”. The word “scan” comes at the mark. Then the file grows into a tall tower, “1,000,000 lines”; the mark goes from the top to the bottom. The console of Nina, “a test on her laptop”: the command of OneFileDemo is there, and the lines “file: 1,000,000 lines, 26 MB” and “scan: 37 ms” come (`demos.log`, run 4, shortened). Last, one second as a bar with 1,000 small parts; 37 of them are blue.

1. The help desk asks: what was pay four? How does the program find this line?
2. It reads the first line: pay one, no. Then pay two, no. Pay three, no. Pay four, yes.
3. To read from the top, line after line, is called a scan.
4. Four lines are nothing. But Fernpay gets one million payments in a day.
5. So Nina makes a test file with one million lines, and asks for the last one.
6. The program reads all of them. This takes about forty milliseconds.
7. A millisecond is a thousandth of a second. So is this quick?

### 9. Two hundred questions

**Picture:** A bar “one second”. Customers, shops and the help desk send questions into it; a counter goes to 200. Then the sum, one line at a time: 200 x 40 ms; = 8,000 ms; = 8 seconds of work. Eight equal blocks of one second stack up, and only one of them fits into the bar “one second”; the seven others are red. Then the same with minutes: in: 8 minutes of work; done: 1 minute; left: 7 minutes. A row of waiting questions grows out of the picture.

1. For one question, it is quick. But in a busy second, two hundred questions come.
2. Two hundred times forty: this is eight thousand milliseconds, or eight seconds.
3. So each second brings eight seconds of work.
4. After one minute, the program got eight minutes of work, and it is seven minutes behind.

### 10. Where does the line begin?

**Picture:** The file as one long strip of characters, the four lines one after the other, each character in a small box, a ruler under it with the positions 0, 15, 29 and 43. At its sentence, each line lifts up: “pay-1 adam 500” with its 14 characters and a box “end of line”: 15. Then line two with its 14: “15 + 14 = 29”, and line three: “29 + 14 = 43”. Under the strip a small list grows, one row at its words: pay-1 0, pay-2 15, pay-3 29, pay-4 43 (`boxes.log`, box 3). The word “index” over the list, blue. Then the question “pay-4?”: a mark goes to the list, 43, and a jump in a bow over the strip lands at position 43; only this line lights up. Last, the same list as a map in an editor: index["pay-4"] gives 43.

1. The program reads so much because it does not know where a line begins.
2. So it writes this down for each line. Pay one begins at the top, at position zero.
3. This line has fifteen characters, with the end of the line. So pay two begins at position fifteen.
4. Line two has fourteen characters, so pay three begins at twenty-nine, and pay four at forty-three.
5. Each key with the position of its line: this list is called an index.
6. For pay four, the program looks into the index, jumps to forty-three, and reads one line.
7. In your own code, this is a map: you give a key, and you get the position at once.

### 11. A thousand in one millisecond

**Picture:** The console of Nina, “a test on her laptop”, goes on: “index: 109 ms, 21 MB”, then “look up 10,000: 9 ms” (`demos.log`, run 4, shortened). Beside it, at “one millisecond”, a bar of this time: with a scan, it holds one fortieth of a question; with the index, a block of 1,000 small dots (one dot is one payment), and 200 of them are blue: “the questions of one busy second”. Then two piles with one scale: file 26 MB, index 21 MB.

1. Nina builds the index for the million lines. This needs a tenth of a second.
2. Now the program finds about a thousand payments in one millisecond. Two hundred are easy.
3. But the index is not free. The file has twenty-six million characters, and the index twenty-one.

### 12. Two writes

**Picture:** The payment program between two places: the file on the left, the index on the right, here both saved on the disk. “pay-5 adam 70” comes. Write 1: the line goes into the file, tick. Then the program gets dark, “stops here”, before write 2. The console of Nina, “a test on her laptop”: grep -w pay-5 index.txt gives nothing; grep -w pay-5 payments.txt gives pay-5 adam 70 (`boxes.log`, box 3). A red mark “not equal” comes between file and index. At “do not agree”, a small picture of the phone with 520 and the report with 480 comes beside it, with the same red mark.

1. And the index has another price. Each new payment now needs two writes: the line, and its key.
2. What if the program stops between the two? Nina tries it with pay five.
3. She asks the index: no pay five. She reads the file: pay five is there.
4. So two places do not agree, only because the program stopped at a bad moment.

### 13. Keep the sum

**Picture:** The file of the day, four lines. The question from the phone of Adam: “sales today?”. The reading mark goes through all lines; the lines of adam go into a sum, the line of rosa stays grey: 500, 520, 480. At “index”, the small index comes beside it: four keys and positions, no name of a shop, grey. The console “a test on her laptop”: “sum: adam 480, 43 ms”, then “kept, 10,000 times: 0.3 ms” (`demos.log`, run 4, shortened). Then a block of phones, “20,000 shops”, one dot is 100 shops. Then the page program gets a small note: “adam 480”. The next question from the phone goes only to this note and comes back at once; the file does not move. The word “cache” at the note, blue. This is the sum of the full day; the clock in the corner says: evening.

1. Now the sum of Adam. The program must read all lines of the day, also those of other shops.
2. It adds only the lines of Adam: five hundred, plus twenty, minus forty.
3. The index does not help here: it knows the keys, and it does not know the shops.
4. One such sum takes forty milliseconds, and twenty thousand shops ask for theirs.
5. So the page program keeps each sum. The next time, it reads no line at all.
6. An answer that you keep, so that nobody must calculate it again, is called a cache.

### 14. A message for each payment

**Picture:** The clock goes back to the morning, and the day begins again. Left the payment program, right the page program with its note “adam 0”, below both the file, empty. Then pay-1: the line goes down into the file, and a small envelope “adam +500” goes to the page program; the note changes to 500 when the envelope lands, and not before. Then pay-2: line, envelope “adam +20”, 520. Under the picture the two real lines of the page program: “message pay-1 adam 500, sum 500” and “message pay-2 adam 20, sum 520” (`live.log`, 1). At the last sentence, a green equal sign between file and note.

1. A cache has a weak point. When the file gets a new line, the kept sum knows nothing about it.
2. So the payment program sends a message: some words that go from one program to another one.
3. Go back to the morning: the kept sum is zero. Pay one comes, with a message: plus five hundred.
4. Pay two comes, with the message plus twenty. The page says five hundred and twenty.

### 15. A message gets lost

**Picture:** The same picture, a clock at 4:00. The page program is dark, a sign “new version”. Its note “adam 520” is saved on its disk. The customer with the drill at the counter. The line “pay-4 adam -40” goes into the file, tick. The envelope “adam -40” goes to the dark program and comes back, three times; the console “the real payment program”: no answer, try 1, try 2, try 3, WARNING: message not sent, given up, the customer sees: done (`live.log`, 1). The envelope falls into a basket, red. Then the page program gets bright again, reads its note: 520, red frame. It looks happy, no error sign. The warning lies under a pile of other papers.

1. At four o’clock, the drill comes back. At this moment, the page program is off for a new version.
2. The payment program writes the line of pay four, minus forty. Then it sends the message.
3. No answer. It tries again, and one more time. After one second, it gives up.
4. Why not wait longer? Because a customer stands at the counter, and the line is already saved.
5. Then the page program starts again, with its last saved sum: five hundred and twenty.
6. It does not know that it missed something. And nobody reads the warning of the payment program.

### 16. Can I get it back?

**Picture:** Four places in a row: file payments.txt, index, page “520”, report “480”. A large question comes over them: “If I delete it, can I get it back?”. The console “a test, with a copy of the file” for each place. Index: it goes away, the reading mark goes through the file, the same index comes back, tick “0.1 s”. Page: the sum goes away, the lines are added, 480 comes, tick. Report: the paper goes away in the same moment, a new one comes, tick. File: it is moved away (a dashed empty place). A hand asks the sum: “480”, and four empty lines with question marks stay; then the index: “pay-4, position 43”, and the amounts stay question marks. Red cross. At the end, the file comes back out of its safe place.

1. Four places know something about Adam: the file, the index, the page, and the report.
2. Which one is right? For each of them, Nina asks: if I delete it, can I get it back?
3. In a test, she deletes the index. The program builds it again from the file.
4. She deletes the sum of the page, and then the report. She adds the lines of the file again.
5. And the file? The sum says only four hundred and eighty. It does not know the payments.
6. So nobody can make the lines again. This is the original.

### 17. The record and its copies

**Picture:** The file goes to the middle and gets a strong blue frame: “system of record”, below it in large letters “the record”. The index, the page and the report stand around it, with arrows from the record to each one, and the sign “derived data”, below it “copies”. At “do not agree”, the page 520 and the record with its four lines stand side by side; the line pay-4 adam -40 lights up, and 520 gets a red cross, the 480 of the report a green tick. Last, a second safe with the same file: “backup”.

1. Such an original is called the system of record. In this video, we say: the record.
2. The others are calculated from it. They are called derived data. We say: the copies.
3. If they do not agree, the record wins, because each payment is written there first.
4. The record has the line minus forty. So four hundred and eighty is right.
5. Nobody can calculate the record again. So save it in another building too, as a backup.

### 18. The pen again

**Picture:** The console “a test on her laptop”, with the real lines of RebuildDemo, part 1 (`demos.log`), under the head “page file”: “pay-4 lost 520 480 WRONG”; “typed 480 480 480”; “pay-5 lost 480 550 WRONG”. Beside it the phone and the record as two cards. A pen writes 480 over 520, a short green. Then a pot of paint at the counter, the line “pay-5 adam 70” goes into the record: 550; its envelope falls down; the phone still says 480, red. Then the envelope with a question mark is the big thing: “the cause”. Last, a wall of small phones, 200, one phone is 100 shops, some of them with a question mark, and one small pen in front of it.

1. What did the developer do yesterday? Nina plays it in a test.
2. The page says five hundred and twenty. She types four hundred and eighty, and it looks right.
3. Then Adam sells paint: pay five, seventy dollars. And this message gets lost too.
4. The record gives five hundred and fifty. The page still says four hundred and eighty.
5. The pen repaired one sum, for one moment. But messages can still get lost.
6. And how many other shops are wrong? Nobody knows.

### 19. Throw it away, and read again

**Picture:** The report paper of the opening, and an arrow from it to the first line of the record: “each evening, from the first line”. Then the phone: the sum 520 falls into a bin, and 0 comes. The record of today with its four lines; the reading mark goes down line by line, and the sum beside it changes at its words: 500, 520, 520 (the line of rosa stays grey), 480, green. Under it the real output of RebuildDemo, part 2 (`demos.log`): line 1 to line 4 with “sum 500, 520, 520, 480”. At the name, the word “rebuild” in blue. Last, the wall of small phones: all red ones get green in one wave.

1. The report was right, because it reads the record from the first line, each evening.
2. Nina does the same for the page, first in a test. She throws the sum away, and begins with zero.
3. Line one: five hundred. Line two: five hundred and twenty.
4. Line three belongs to Rosa, so nothing changes. Line four: minus forty. Four hundred and eighty!
5. To read the record again from the first line, and make the copy new, is called a rebuild.
6. Nina need not know which message was lost. And the rebuild repairs all other shops too.

### 20. The old sums stay until the end

**Picture:** The console “a test on her laptop”: “rebuild: 135 ms” and “20,000 shops, adam 480” (`demos.log`, run 4, shortened). A short bar 0.135 s for one day, and a bar for 365 days: about 50 s, one minute as a scale. Then the picture of the change: the phone is connected to a card “old sums”. Beside it grows a card “new sums”, line by line, while the phone still shows the old one. At “in one step”, the line from the phone jumps to “new sums” in one moment, and the old card gets grey and goes away.

1. How long does a rebuild take? For one day, a little more than a tenth of a second.
2. For a full year, it is still less than a minute.
3. But nobody wants to see half a sum. So she builds the new sums beside the old ones.
4. The page still shows the old ones. When the new ones are ready, it changes to them in one step.

### 21. A payment in the middle

**Picture:** The record with lines 1 to 4, the reading mark after line 2, the new sum 520. Now “pay-5 adam 70” comes: its line goes to the end of the record (line 5), and its envelope “+70” flies to the new sum. Way one, red: the envelope is added at once: 590; then the mark reads line 3, line 4 (550), and line 5: +70 again, 620; beside it “record 550”. Then back to the moment before. Way two: a cross on the envelope, “count lines only”. Under the sum a small field comes: “up to line 2”, it goes 3, 4, 5 with the mark: 520, 480, 550, green. The two real lines of RebuildDemo, part 3 (`demos.log`): “msg + line 620 550 WRONG” and “only lines 550 550” (head “page file”; msg is short for message).

1. But shops sell all the time. The rebuild has read two lines, and now pay five comes.
2. The payment program adds line five to the record, and it sends a message.
3. The page program adds seventy from the message. Then it reads up to line five: seventy again.
4. So one payment counts two times, and the new sum is wrong too.
5. Nina makes a rule: the sum counts only lines, and never messages.
6. Beside the sums, the program notes how far it is: up to line five. So each line counts one time.

### 22. The next lost message

**Picture:** The page program with its note: “550, up to line 5”. An envelope now has only two words on it: “new line”. Good case: it lands, the program goes to the record, reads what comes after its last line, and writes the sum and the line into one frame together. Then the lost case: “pay-6 adam 30” goes into the record as line 6, the envelope falls down. The phone says 550, yellow, “late”. A clock on the page program goes around one time: one minute. The program looks: line 6 is new, the sum goes to 580, up to line 6, green. The real lines of RebuildDemo, part 4 (`demos.log`). Last, two cards: “before: wrong until somebody sees it”, red, “now: late for one minute at most”, green.

1. Then what is the message for? It makes the page quick: it says that a new line is there.
2. The page program reads all lines after its last one. It saves the sum and the line in one step.
3. Now a message gets lost again. The record has line six, and the page is only at line five.
4. But the page program also looks by itself, each minute. It finds line six, and adds it.
5. So a lost message makes the page late, for one minute at most, and not wrong for ever.

### 23. First the record

**Picture:** Two lanes, one below the other. Lane one, “first the page”: the page says 480, the payment program gives +70, and it says 550; then the payment program gets dark; the record has no line pay-5. A rebuild runs: the page goes back to 480, and the sale of 70 is gone, a question mark with a customer behind it. Red (`boxes.log`, box 7: page 550, record 480, then both 480). Lane two, “first the record”: the line pay-5 adam 70 goes into the record; the program gets dark before the message; the page says 480, yellow, “late”; one minute later: 550, green (`boxes.log`, box 7, and `live.log`, 4). At the last sentence a strong arrow from the record to the copies, and a crossed thin arrow back.

1. What comes first, the record or the page? Try the page: plus seventy. Then the program stops.
2. The customer paid, and the record has no line. The next rebuild takes the seventy off the page.
3. Now the record first. The line is there, and then the program stops, before the message.
4. The page is late. One minute later, it reads the line.
5. So write the record first. A copy can get a missing line from the record, and never the other way.

### 24. Who sees it first?

**Picture:** Night, a moon. The page program with a small bug sign: a line of rosa goes into the sum of adam. Then a small check program comes: it reads the record from the first line and has its own sums. A table with two columns, “record” and “page”, both with the head “up to line 5”: adam 550 and 570, rosa 20 and 0; both rows get red (an example). A bell rings on the phone of Nina; Adam sleeps. Then three cards in order, with the numbers 1, 2, 3: find the fault, repair the program, rebuild. Last, the same picture with the order turned around: rebuild with the old program gives 570 again, red.

1. Code can have a fault too. For example, it adds a line of Rosa to the sum of Adam.
2. So each night, a small check program reads the record from the first line, and makes its own sums.
3. It compares them with the sums of the page, both up to the same line.
4. If one sum is different, it calls Nina, before Adam sees it.
5. She repairs the program first, and then starts a rebuild. Or the same fault comes again.

### 25. One map

**Picture:** The map, drawn from the left to the right: the payment program, one arrow to the record in the middle (strong blue frame), a backup behind it. From the record three arrows to the copies: index (“what was pay-4?”), page “Sales today” (“what did I sell?”), report (“the full day”). At “data system”, one thin frame comes around all of them, with this name. Each copy gets its question at “one question” and a small clock “can be late”. The check program stands between record and page. At “the bank”, a bank comes on the far left with its own book: “the record of the moved money”. Between the two records a thin double arrow: “compare each day”. This map has all names of the film; it comes only here as a full picture.

1. Now the full picture. The payment program writes into the record first.
2. The copies come from the record: the index, the page and the report.
3. All these places and programs together are called a data system.
4. Each copy answers one question quickly, and each one can be late.
5. So know two things about each copy: where its record is, and how to build it again.
6. And the bank? Its book is the record of the moved money. Our file is the record of the sales.
7. Compare the two each day.

### 26. When the record is enough

**Picture:** A small kiosk with one file: “50 payments in a day”. A question comes, the reading mark goes through the 50 lines, and the answer comes at once, green; the places for index and cache stay empty with dashed frames. Then the file turns into a table in a database: the rows pay-1 to pay-4 with the columns key, shop, dollars. On the database a small index that is part of it; a new row and its key go in together, in one frame, tick. Last, a stopwatch beside a question: only when it is red, a copy comes out of the record.

1. Do you always need copies? No. Each copy is more work, and it can be wrong.
2. A small shop has fifty payments in a day. You do not feel the time to read fifty lines.
3. So begin with the record only: one file, or a database. A database is a program that keeps data.
4. It keeps the lines in a table, and it writes a line and its index in one step.
5. Make a copy of your own only when you measured that a question is too slow.

### 27. Dos and don’ts

**Picture:** The board with the dos on the left and the don’ts on the right, each line at its sentence with a small picture of the film. Do: one record for each fact (the blue file). Do: the record first (the strong arrow). Do: try the rebuild (the reading mark). Don’t: type over a copy (the pen). Don’t: delete the record (the empty dashed place).

1. Do name one record for each fact. With two originals, nobody knows which one is right.
2. Do write the record first, because each copy can follow later.
3. Do keep a program for each rebuild, and try it before you need it.
4. Do not type over a copy, because the next lost message makes it wrong again.
5. Do not delete the record because a copy looks the same. No copy has all the facts.

### 28. Adam again, and your turn

**Picture:** The shop of the opening in the evening. On the laptop of Nina, the page program changes to “new version: counts lines”. The phone: $520, then the page is built new: $480, green, and the report with $480 beside it, an equal sign. Then a small calendar goes on some days, a clock at 4:00, the page program is dark for “new version”, an envelope falls down. The program starts again and reads one line, as in `live.log`, 3: “start: line 4, pay-4 adam -40, sum 480” (here with no amounts, because this is another day). Adam puts his phone away and closes the shop. Then a card “Your turn” with two empty lines: “The record of this sum is: ...”, “I build it again with: ...”.

1. Nina starts the new version of the page program, and then the rebuild.
2. Adam opens his page again: four hundred and eighty, as in the report.
3. Some days later, the page program is off again, and a message gets lost.
4. It starts again, and reads the missing line. Nobody types, and Adam sees the right sum.
5. Now it is your turn. Take one sum on a page of your own app.
6. Write down where its record is, and how you build the sum again.
7. Then do it one time with test data.
