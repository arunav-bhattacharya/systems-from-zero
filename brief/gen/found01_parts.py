"""The seven parts of lesson found-01: one part for each chapter of the film (videos/films/found-01), with Adam, Rosa, Nina, the three programs of Fernpay,
the four payments of the day and the same sums. The film tells the story, the stage is the map, and these texts are the work at the desk."""

P0 = """Two programs of Fernpay made a sum for the same day of Adam, and the sums are not equal. To know which one is right, look at how each one is made.

Adam has a hardware shop, and his customers pay with the app Fernpay. Nina is a developer there. Three programs work for him:

| Program | What it does | When |
|---|---|---|
| payment program | takes a payment, and writes it down | at each payment, and a customer waits |
| page program | gets a short message for each payment, adds it, and shows the sum on the page "Sales today" | all day |
| report program | reads all payments of the day, and adds them | one time, in the evening |

And this is the day that we use in all parts:

| Payment | Shop | Dollars | What happened |
|---|---|---|---|
| `pay-1` | adam | 500 | a ladder |
| `pay-2` | adam | 20 | screws |
| `pay-3` | rosa | 20 | a cake, in the bakery of Rosa |
| `pay-4` | adam | -40 | a customer brings back a drill from an earlier day |

The report says 500 + 20 - 40 = 480. The page says 520, so the 40 dollars are missing there. Adam gets 480 dollars from Fernpay. If he uses 520 for his tax, he pays too much.

The box plays this day on your computer. It is the first box of the course, so here is what you need.

What is the folder `labs`? The labs are small programs in the folder `labs` of this course. Gradle is the tool that builds and starts them. `./gradlew` is its command, and it gets all other parts by itself. The page "Set up the labs" says how you get the folder, and what to install first. For this lesson, you need only its parts 1 and 3.

What is a terminal? It is a window in which you type commands. On a Mac and on most Linux computers, its name is Terminal. You type or paste a line and press Enter, the computer does the work, and then it prints an answer. Many commands have options: short words after the command that begin with `-`, and change what it does.

Under a figure, you often see the name of a log, for example `live.log`. This is the saved output of our test. All logs of this lesson are in the folder `brief/runs/found-01` of the course.

Next action: open a terminal, go into the folder `labs`, and run the box."""

P1 = """Write each payment as one line at the end of a file. Give each one a key. Then the payment is still there after a stop, and you can ask for it.

```text
pay-4 adam -40
```

| Piece | Name | Why it is there |
|---|---|---|
| `pay-4` | the key | so that you can ask for this payment, and for no other one |
| `adam` | the shop | so that you can add the payments of one shop |
| `-40` | the amount in dollars | minus, because the money goes back |

A program never changes an old line. The drill that comes back does not make the sale of the drill untrue. It is a new fact, so it gets a new line. Then you can see later what happened, and in which order.

A key must belong to one payment only. Look at what does not work:

| You ask for | Lines that you get |
|---|---|
| `20` | two: `pay-2` and `pay-3` |
| `adam` | three |
| `pay-3` | one |

Now stop the program. Its variables are in memory, and memory is empty after a stop. A file is on the disk, and it stays. Data that is still there after a stop is called durable.

One gap is left. When a program writes, the system can first keep the line in memory, and put it on the disk some seconds later. If only the program stops, nothing is lost. If the power fails in these seconds, the last lines can be lost. The lesson "The page cache, writeback and fsync" shows the command that closes the gap.

In real life, a line has more fields, for example a time. Here, each day has its own file, so a line needs no date.

Next action: run the box, and write the day of Adam into a file."""

P2 = """A program that does not know where a line begins must read from the top. An index tells it the position, and then one jump is enough.

To read line after line until you find the key is called a scan. This is the calculation for a file with one million lines:

```text
one scan:  about 40 ms
questions: 200 in a second
200 x 40 = 8,000 ms = 8 seconds
```

A millisecond (ms) is a thousandth of a second. So with one reader, seven of eight questions wait. And the scan grows with the file. With five million lines, it took 178 ms.

An index is a small list: each key, and the position at which its line begins. The line `pay-1 adam 500` has 14 characters, and the end of the line counts as one more. So the next line begins at 15:

```text
pay-1 0
pay-2 15
pay-3 29
pay-4 43
```

In the program, such a list is a map, for example a `HashMap` in Java and Kotlin. It finds a key with no scan.

What we measured on a Mac:

| One million lines | Result |
|---|---|
| scan to the last line | 35 to 37 ms |
| build the index | 102 to 109 ms |
| find 10,000 payments with the index | 9 to 10 ms, so about 0.001 ms for one |
| size of the file | 26 MB (million characters) |
| size of the index, saved in a file | 21 MB |

The file was already in the memory of the Mac, because the program had just written it. A first read from the disk takes longer.

The index is so large because our lines are short. A real line with name, time and address is much longer, and its key is not.

The other price comes at each new payment: two writes, the line and its key. If the program stops between them, the file knows the payment and the index does not. Your box shows this.

A question for one payment by its key, while a person waits for the answer, is called operational work. A question that reads all payments of a year is called analytical work. An index helps only the first kind. The lesson about columns comes back to this.

Next action: run the box. Before you read the output, guess how much quicker the index is."""

P3 = """Keep an answer that you need again and again, and you read nothing. But then each new line makes the kept answer wrong, and somebody must tell it.

The sum of Adam needs all lines of the day, because his lines stand between the lines of other shops. With a million lines, this took 38 to 43 ms. The index of the last part does not help: it knows keys, and no shops. With 20,000 shops that look many times a day, this is the problem of the last part again.

So the page program keeps the sum of each shop. This is a cache: an answer that you keep, so that nobody must calculate it again. To read the kept sum 10,000 times took 0.3 ms.

How does the cache get a new payment? The payment program sends a message, some words from one program to another one:

| Time | Line in the file | Message | Page |
|---|---|---|---|
| morning | `pay-1 adam 500` | +500 | 500 |
| noon | `pay-2 adam 20` | +20 | 520 |
| 4 o'clock | `pay-4 adam -40` | lost | 520 |

Why does a message get lost? This happens often: the program that must read it is off for some seconds, because the team starts a new version. This is what the payment program printed in our test, a little shortened:

```text
pay-4 adam -40, line written
no answer, try 1
no answer, try 2
no answer, try 3
WARNING: message not sent, given up
the customer sees: done
```

It gives up after one second, because a customer stands at the counter. For the customer, all is right: the line is saved. The page program starts again with its saved sum, 520. It cannot know that it missed something. So no program shows an error to a person.

A try can also arrive, and only its answer gets lost. Then the next try adds the amount two times. So "try for longer" is no cure.

Next action: run the box, and lose the message of `pay-4` yourself."""

P4 = """Ask of each place: if I delete it, can I get it back? If yes, it is a copy. If no, it is the record.

| Place | Delete it | Can you get it back? |
|---|---|---|
| index | keys and positions are gone | yes, read the file and build it again |
| sum of the page | 520 or 480 is gone | yes, add the lines again |
| report | the paper is gone | yes, run the report program again |
| file `payments.txt` | the payments are gone | no |

Why not? The sum says 480. This can be 500 + 20 - 40, or 480 in one payment, or a hundred small ones. The index says that `pay-4` begins at position 43, and not what stood there. Each copy kept only what its question needs.

The place that you cannot calculate from the others is the system of record. Some people also say: the source of truth. On this page, we say the record. (In other texts, "record" can also mean one line. Here it is always the full file.)

Everything that is calculated from it is derived data: the index, the sum, the report. We say: the copies.

From this comes the rule for each fight between two places: the record wins. Each payment is written there first, and a copy can miss one. The page says 520, the record has the line with -40, so 480 is right.

Two edges:

- The record can be wrong too, if somebody typed a wrong amount at the counter. Then correct the record, with a new line. The copies follow. Never do it the other way.
- Nobody can calculate the record again, so it needs a backup: the same file, saved in another building. A backup of yesterday does not have the payments of today. The lessons about replication show how to lose less.

Is the product important? No. The same database can hold the record of one fact, and a copy of another one. Only the way of the data decides: where is a fact written first?

Next action: run the box, and delete the three places one after the other. The file comes last, and you save it first."""

P5 = """A typed sum repairs one moment. A rebuild repairs the copy, and a page that counts lines repairs itself.

This is the repair by hand, in a test. The record wins each time:

| What happens | Page | Record |
|---|---|---|
| the message of `pay-4` is lost | 520 | 480 |
| a person types 480 | 480 | 480 |
| the message of `pay-5` (70 dollars) is lost | 480 | 550 |

The cause stays, and the person repaired only the shop that called. A payment that comes while the person types is lost for the page too.

A rebuild needs no idea of what went wrong. Set the sum to zero, and read all lines again from the first one, in their order. To read old lines again in this way is also called a replay. The sum goes 500, 520, 520, 480. Forget the step "set to zero", and each line counts two times.

On a page that people use, do it like this:

1. Build the new sums beside the old ones. The page still shows the old ones.
2. Note beside the new sums how far you are, for example "up to line 4".
3. Read on until no new line is there.
4. Let the page change to the new sums, in one step. Then delete the old ones.

For a million lines and 20,000 shops, this took 130 to 137 ms. For 365 such days, this makes about 50 seconds (365 x 0.135).

Why the note in step 2? Because a payment can come in the middle:

| The page counts | `pay-5` comes in the middle | Sum |
|---|---|---|
| messages and lines | its message adds 70, and its line adds 70 | 620 |
| only lines, and notes the last one | its line adds 70 | 550 |

Keep this rule also after the rebuild. The message then says only "a new line is there". The page program reads all lines after its last one. It saves the sums and the line together, in one step, because a stop between two saves makes them disagree. And it looks by itself each minute, also with no message.

So a lost message does no harm for long: the page is late for one minute at most. If the page program itself is off, it reads the missing lines when it starts again.

Next action: run the box. It plays the four cases."""

P6 = """Write the record first, and the copies after it. Then each stop in the middle leaves a copy that is late, and not a payment that nobody knows.

| Order | The program stops in the middle | Repair |
|---|---|---|
| first the page, then the record | the page says 550, and the record has no line | none. The next rebuild takes the 70 dollars off the page |
| first the record, then the page | the record has the line, and the page is late | the page reads the line at its next look |

So tell the customer "paid" only when the line is in the record.

Without a check, Adam sees a wrong copy first. So a small check program runs each night. It makes its own sums from the first line, and compares them with the page, both up to the same line. If one is different, it calls Nina.

She looks for the fault in the program, repairs it, and only then starts a rebuild. In the other order, the old program makes the same fault again.

All these places and the programs between them are together called a data system:

| Place | Role | Its question |
|---|---|---|
| file of payments | record | what happened? |
| index | copy | what was `pay-4`? |
| page "Sales today" | copy | what did I sell until now? |
| report | copy | what was the full day? |
| backup | the record again, saved in another building | what if the disk breaks? |

And the bank? It has its own book. For the money that it moved, this book is the record. For the sales, it is the file of Fernpay. So each fact has one record, and a program compares the two each day.

How much of this do you need?

| You have | Take |
|---|---|
| 50 payments in a day | one file or one table, and read all lines |
| questions by key, in a database | an index of the database. It writes row and index together |
| a question that is too slow, and you measured it | a copy of your own, with a rebuild and a check |

In the lab, the record has the name `PaymentLog`. A file to which a program only adds lines is called a log. The lab has three kinds of lines: `AUTHORIZED` (the bank keeps the money ready), `CAPTURED` (the money moves) and `REFUNDED` (it goes back). Amounts are in cents there.

Next action: run the last box. Then take one sum of your own app, and write down its record and its rebuild."""

ANALOGY = ("The original of your birth certificate is in a book at the town office. Your school and your bank have photocopies. If your name is wrong on one photocopy, you can take a pen. Then it looks right, but nobody can trust it. Better, you go to the office and get a new photocopy. And if the book is wrong, they correct the book first.\n\n"
           "So the book is the record, a photocopy is a copy, and a new photocopy is the rebuild.\n\n"
           "The picture stops here. A photocopy never changes, because your birthday never changes. A page with sales must follow the record all day. So it can miss something, and it must be able to find this out.")


def sections(figs, tries, refs):
    return [
        {"h": "Two sums for one day", "q": "Why do the page and the report not agree?", "next": "Where is a payment written down?",
         "steps": [1, 4], "body": P0, "figure": figs["ways"], "try": tries["day"], "box": "analogy"},
        {"h": "One line for each payment", "q": "How does a program keep a payment, and find it again?", "next": "How do you find one line in a million?",
         "steps": [5, 7], "still": "5.96", "body": P1, "figure": figs["line"], "refs": refs["file"], "try": tries["file"]},
        {"h": "Find one line in a million", "q": "How do you find one payment quickly?", "next": "And the sum of a shop?",
         "steps": [8, 12], "still": "10.96", "body": P2, "figure": figs["index"], "refs": refs["index"], "try": tries["index"]},
        {"h": "The kept sum, and a lost message", "q": "Why does the page say 520?", "next": "Which of the places is right?",
         "steps": [13, 15], "still": "15.96", "body": P3, "figure": figs["lost"], "try": tries["cache"]},
        {"h": "Can I get it back?", "q": "Which place holds the truth?", "next": "How do you repair the page?",
         "steps": [16, 17], "still": "17.96", "body": P4, "figure": figs["record"], "refs": refs["record"], "try": tries["delete"]},
        {"h": "Build the page again", "q": "Why does a repair by hand fail, and what works?", "next": "How does it stay right?",
         "steps": [18, 22], "still": "19.96", "body": P5, "figure": figs["middle"], "refs": refs["log"], "try": tries["rebuild"], "box": "mistake"},
        {"h": "First the record", "q": "What do you write first, and who sees a wrong copy?", "next": "Build it in the lab",
         "steps": [23, 28], "still": "25.96", "body": P6, "figure": figs["order"], "refs": refs["db"], "try": tries["order"], "box": "world"},
    ]
