# Two-phase commit: storyboard

**Claim:** Each database first promises that it can commit. One line in a log decides. Only then does each database commit, so in the end both have the change, or none has it.

**The idea:** A customer pays 30 dollars for lunch with a wallet app. The app says that the payment failed, but the money is gone from the wallet, and the café did not get it. Max, a developer, finds two commits with a broken connection between them. The sale of a house at a lawyer shows the cure one time, in steps 3 and 4. Then Max builds the cure from the ground with one database: a transaction, a commit, a crash, the line in the log, a lock. After it he goes back to the two databases: a prepared change, a coordinator, the two phases, a crash at each place, and the recovery.

| Real thing | In the story |
|---|---|
| The coordinator (the payment service) | The lawyer |
| The two databases | The buyer and the seller |
| The prepared changes | The check and the key on the desk |
| The COMMIT line in the log | The signed line in the register |
| Commit on each database | The seller gets the check, the buyer gets the key |

## Where the comparison stops

1. A lawyer can call the buyer and the seller. A database in doubt has nobody to ask: it waits, with its lock, until the coordinator comes back. Steps 22 and 23 show it.
2. The names, the amounts and the issue are examples. The SQL outputs, the log lines, the 34 bytes of the commit line and the wait of 10 seconds are from real runs with PostgreSQL 18 on our computer (brief/runs/txn-07).
3. The two wrong numbers of step 11 (70, then 95) are a calculation of what happens without a lock. PostgreSQL takes the lock by itself, as the consoles of this step show.

## Steps

| Step | Title | View | About |
|---|---|---|---|
| 1 | The payment that failed, and the money that went |  | 37 s |
| 2 | Half a payment |  | 44 s |
| 3 | Who gives first? |  | 20 s |
| 4 | Two promises, then one signature |  | 28 s |
| 5 | What the payment needs |  | 34 s |
| 6 | Two changes belong together |  | 36 s |
| 7 | What is a transaction? |  | 38 s |
| 8 | What does commit mean? |  | 43 s |
| 9 | What does a crash take away? |  | 41 s |
| 10 | One line on the disk |  | 45 s |
| 11 | Two payments, one wallet |  | 40 s |
| 12 | Two databases, two logs |  | 35 s |
| 13 | Saved, but not final |  | 41 s |
| 14 | Who decides? |  | 34 s |
| 15 | Phase one: prepare |  | 30 s |
| 16 | One line decides |  | 30 s |
| 17 | One no stops the payment |  | 28 s |
| 18 | Phase one, by hand |  | 36 s |
| 19 | Phase two, by hand |  | 28 s |
| 20 | The same order in code |  | 23 s |
| 21 | A crash at each place |  | 39 s |
| 22 | The coordinator stops |  | 26 s |
| 23 | The next payment waits |  | 27 s |
| 24 | The log ends the doubt |  | 34 s |
| 25 | All parts in one picture |  | 25 s |
| 26 | Where you meet it |  | 30 s |
| 27 | When to use it |  | 32 s |
| 28 | Dos and don’ts |  | 39 s |
| 29 | The café again, and your turn |  | 36 s |

Total: about 16:17.

### 1. The payment that failed, and the money that went

**Picture:** A customer in a café with her phone. The app: lunch, $30.00, Pay. Then: payment failed, and a balance of $70.00. Behind the scene, a switch box with two switches, wallets and payouts. The first switch goes on, the second one stays off. At the title, one bar joins the two switches, and both are on.

1. A customer pays thirty dollars for lunch with your wallet app.
2. The app says: payment failed. So she pays again, with her card.
3. But thirty dollars are gone from her wallet, and the café did not get them.
4. Behind the app, one payment changes two databases: wallets, and payouts for the cafés.
5. The first database saved its change. Then the connection to the second one broke.
6. The cure is two-phase commit: both databases make their change, or none of them does.
7. In this video, you see how two databases agree, what a crash does, and when you need it.

### 2. Half a payment

**Picture:** Max, the issue on GitHub, then the way of the payment: the app, the payment service, two databases. A terminal in the look of oh-my-zsh. Typed: grep txf-1 payments.log. The real lines of the log, and the two balances: $70.00 and $0.00, both red.

1. Max is a developer, and his team builds this wallet app.
2. He gets an issue: the payment failed, but the wallet has thirty dollars less.
3. One program does all payments: the payment service.
4. It writes a line into a file for each thing that it does.
5. Max searches this file, the log, for the number of the payment: txf-1.
6. Wallets committed: it saved its change for good. Then payouts failed.
7. So the wallet has seventy dollars in place of one hundred, and the café has zero.
8. Each database did its own work right, but the payment is only half done.
9. A second try can fail too, or the program can stop first. So Max needs a better plan.

### 3. Who gives first?

**Picture:** The office of a lawyer in soft 3D. The buyer stands at the left with a check, the seller at the right with a key. Two cards show the two bad orders, each with a cross.

1. People know this problem, for example when they sell a house.
2. If the buyer pays first, he can lose his money and get no key.
3. If the seller gives the key first, she can lose the house and get no money.
4. So they do not trade alone. They go to a lawyer.

### 4. Two promises, then one signature

**Picture:** The desk of the lawyer. The check goes from the buyer to the desk, the key from the seller to the desk. The register is open, and one line gets a signature. Then the check goes to the seller, and the key to the buyer.

1. The buyer puts a bank check on the desk, and the seller puts the key beside it.
2. The two parts stay on the desk until the lawyer decides. Nobody takes a part back.
3. Then the lawyer signs one line in the register: sold.
4. This line decides. Only after it, the seller gets the check, and the buyer gets the key.
5. If the check does not come, the lawyer signs nothing, and gives the key back.

### 5. What the payment needs

**Picture:** A table with two columns, the sale and the payment. One row comes for each need, and its place for the name is still pale: a question mark. At the end, one database comes near: wallets.

1. Max wants the same for his payment: first two promises, and then one line that decides.
2. On the desk, the check is not with the buyer any more, and not yet with the seller.
3. So the payment needs this state in the middle: a change that is saved, but not final.
4. It needs one line that decides, in a place where no crash can remove it.
5. And it needs one program that does the job of the lawyer.
6. Max starts small, with only one database. How does one database keep its word?

### 6. Two changes belong together

**Picture:** Two wallets as cards with their amounts, and under them the sum. Ten dollars leave the first card, the program stops, and the sum falls from $150 to $140, in red. Then a frame closes around the two changes: one package.

1. In the wallets database, each wallet is one row of a table.
2. Our customer has one hundred dollars, and a friend has fifty: together one hundred and fifty.
3. She sends ten dollars to the friend. For the database, these are two changes.
4. Ten less in the first row, and then ten more in the second row.
5. What if the program stops after the first change?
6. Then the rows say ninety and fifty, together one hundred and forty. Ten dollars are nowhere.
7. So the two changes must be one package: both happen, or none of them.

### 7. What is a transaction?

**Picture:** The SQL console of the wallets database, with the real output. Typed: BEGIN. The update, the program that is stopped, a new console, and the balance 10000 again. At the right the package: open, then taken back.

1. Max tries it on his laptop, in a console: a window for commands to the database.
2. The word begin opens the package. From now on, the database keeps his changes together.
3. He takes ten dollars out of the first wallet. The database counts in cents, so it is one thousand.
4. Now he stops this console hard, before the second change.
5. He opens a new console and looks. The wallet has its one hundred dollars again.
6. The package was not complete, so the database took the first change back.
7. This package has a name: a transaction. Its changes happen all together, or not at all.

### 8. What does commit mean?

**Picture:** Two consoles of the same database side by side. The left one reads 9000 and 6000, the right one 10000 and 5000. Typed: COMMIT. Then the right one reads 9000 and 6000 too. Under them the two ends of a transaction: commit, roll back.

1. When does the friend see the ten dollars? Max opens a second console beside the first one.
2. In the first console, he does both changes. It reads ninety and sixty dollars.
3. But the second console still reads the old numbers: one hundred dollars, and fifty dollars.
4. That is right. The package is open, so the first console can still take it back.
5. And nobody must work with a number that can go away again.
6. Then he writes commit, and now the second console reads the new numbers too.
7. To commit means: the package is complete, everybody sees it, and nobody can take it back.
8. The other end is roll back: the database removes each change of the package.

### 9. What does a crash take away?

**Picture:** The inside of a database server: memory at the top, disk at the bottom. The two rows with their new numbers stand in the memory. The power goes, the memory is empty, the disk stays. A terminal. Typed: docker compose kill db. After the start, the console still reads 9000 and 6000.

1. A computer works in its memory, because the memory is fast.
2. But memory needs power: when the computer stops, all of it is gone. The disk keeps its content.
3. A crash is such a stop: at any moment, with no warning, also in the middle of a job.
4. The database changed the two rows in its memory. What if it stops right after the commit?
5. His database runs in a container, a closed box for one program. One command can kill it.
6. He starts it again and looks: ninety and sixty. The change is still there.
7. So the database did not trust its memory. It wrote something on the disk before the crash.

### 10. One line on the disk

**Picture:** The same server. First try: two writes to two places on the disk, a crash between them, red. Then the log of the database: a paper strip on the disk with three lines, the two changes and COMMIT. After a crash the database reads it. Two cases: with the line, without the line.

1. The first idea: at the commit, write each changed row to its own place on the disk.
2. But these are two writes. A crash between them leaves half of the package on the disk.
3. So the database first writes the full package at the end of one file: its log.
4. This log is not for people. The database needs it for its own work.
5. The last line says commit. It has only thirty-four bytes, and a half line does not count.
6. When this line is safe on the disk, the database answers: commit.
7. After a crash, it reads its log. With the line, it makes the changes again.
8. Without the line, the package never happened. So one line decides about all changes.

### 11. Two payments, one wallet

**Picture:** One wallet with $100. Two payments come at the same moment, lunch $30 and coffee $5. Without a lock: both read 100, one writes 70, the other one writes 95, red. With a lock: two consoles, the second one waits, and then reads 6500.

1. One more danger. Max sets the wallet back to one hundred dollars.
2. Two payments come at the same moment: a lunch for thirty dollars, and a coffee for five.
3. Both read one hundred. The lunch writes seventy, and then the coffee writes ninety-five.
4. But the right number is sixty-five. The thirty dollars for the lunch are lost.
5. So the first payment takes a lock on the row: nobody else can change it. The second one waits.
6. When the first one commits, the lock opens. The second one reads seventy, and writes sixty-five.
7. The lock has a price: until the end of a transaction, nobody else can change this row.

### 12. Two databases, two logs

**Picture:** The camera goes back out of the wallets database. The big picture: the payment service, wallets and payouts, each one with its own log. Three tries on a line of time, each with a crash at its gap: red.

1. Now Max goes back to the lunch. It changes two databases, and each one has its own log.
2. A transaction lives in one database. So this payment needs two of them, with two commit lines.
3. First wallets, then payouts? After a crash between them, thirty dollars are gone.
4. First payouts, then wallets? Then the café gets thirty dollars that nobody paid.
5. Both at the same moment? One can still say no, when the other one is already final.
6. Two lines on two disks always have a gap between them, and a crash fits into this gap.

### 13. Saved, but not final

**Picture:** Three columns: open, prepared, committed. Three questions as rows: is it still there after a crash, can it still go back, do others see it. Open and committed get their answers first. Then the column in the middle comes, with the lock and the paper strip.

1. Max knows two states of a change. An open one is lost in a crash.
2. A committed one stays on the disk, but nobody can take it back.
3. So an open change is too weak for a promise, and a committed one is too late for a no.
4. The payment needs the state between them, as the check on the desk.
5. The database writes the change into its log, keeps the lock, and shows the change to nobody.
6. It is still there after a crash, and it can still go both ways: commit, or roll back.
7. Its name is prepared. A prepared change is a promise: I can commit at any time.

### 14. Who decides?

**Picture:** The big picture: wallets has a prepared change, and payouts did not answer yet. First wallets decides alone, and payouts says no: red. Then the payment service stands in the middle as the coordinator, asks both, and gets a log of its own.

1. Each database can give such a promise. But who says the word commit?
2. Wallets knows only its own answer. If it commits alone, payouts can still say no.
3. Then half a payment is back. So one program must ask both, and hear both answers.
4. This program is the coordinator. In the app of Max, the payment service does this job.
5. But this program can crash too, and then its memory is empty.
6. So it does what a database does: it writes its decision into a log of its own, on a disk.

### 15. Phase one: prepare

**Picture:** The big picture with all its parts. The change drops into each database and turns violet: prepared. A lock closes on each row. A yes goes back from each side. Under each database: what others read.

1. Now the lunch goes through all parts: thirty dollars from the wallet to the café.
2. In phase one, the coordinator sends each database its change, and then the word prepare.
3. Wallets locks the row of the customer, and writes the change into its log.
4. Then it answers yes. This yes is the promise.
5. Payouts does the same with the row of the café, and it answers yes too.
6. Nothing is final now. Everybody still reads the old numbers.

### 16. One line decides

**Picture:** The same two boxes. The log of the coordinator opens in the middle, and one line is written: txf-1 COMMIT. Then the word commit goes to each side, the two blocks turn green, and the locks open.

1. The coordinator has two yes answers, so it writes one line into its log: commit.
2. It waits until this line is safe on the disk.
3. This is the commit point: from now on, the payment happens, also if a program stops.
4. In phase two, the coordinator tells each database to commit.
5. Each database makes its change final, shows it to everybody, and opens its lock.
6. Prepare first, then commit: these are the two phases, so the name is two-phase commit.

### 17. One no stops the payment

**Picture:** The same two boxes. The right one refuses the block: the account of the café is closed. The log stays empty. The block at the left goes out of its box, and the balance is $100.00.

1. What if one database cannot save its change?
2. For example, the café closed its account, so payouts refuses the new entry.
3. Then payouts answers no, and the coordinator writes no line into its log.
4. It tells wallets to roll back: to remove the prepared change.
5. The wallet still has one hundred dollars, and no row is locked.
6. No answer counts as a no too: then both databases get roll back. No line, no payment.

### 18. Phase one, by hand

**Picture:** Two SQL consoles, one for each database, with the real commands and the real output. First the setting that is 0, then 10. Typed: PREPARE TRANSACTION. After it, the balance still reads 10000.

1. Max does it by hand now, with one console for each database. He plays the coordinator.
2. His database program is PostgreSQL. At first, its limit for prepared changes is zero.
3. So he sets the limit to ten, and starts the database again.
4. In wallets, he begins a transaction and takes thirty dollars out.
5. Then he writes prepare transaction, and a name: the number of the payment, and the database.
6. The wallet still reads one hundred dollars, because the change is not final.
7. In payouts, he does the same for the café: thirty dollars more, and prepare.

### 19. Phase two, by hand

**Picture:** The same two consoles. A list of the server shows the two prepared changes. A terminal. Typed: echo "txf-1 COMMIT" >> coordinator.log. Then COMMIT PREPARED in each console, the new balances 7000 and 3000, and the empty list.

1. A list shows both changes. Here, one server runs both databases. The real app has two servers.
2. Now comes the decision. Max writes the line into a file, the log of the coordinator.
3. Only after it, he writes commit prepared in each console, with the same names.
4. The wallet reads seventy dollars, and the café reads thirty.
5. He looks at the list again. It is empty: nothing waits, and no row has a lock.

### 20. The same order in code

**Picture:** The editor with the Kotlin code of the coordinator, eight lines. At the right three cards: prepare, the line, commit.

1. In the payment service, this is a short piece of code in the language Kotlin.
2. First, prepare on each database. If one fails, roll back, and stop.
3. Then write the line, and wait until the disk has it.
4. Only then, commit on each database.
5. The order protects the payment: the line must be on the disk before the first commit.

### 21. A crash at each place

**Picture:** The way of the payment as five stations on one line: prepare, prepare, the line, commit, commit. A red flash goes from place to place. For each place: what the log says, and the end on each side. No place gives half a payment.

1. Is this really safe? Max stops the coordinator at each place, and looks into its log.
2. A crash before the line: the log is empty, so no database got the word commit.
3. The coordinator starts again and sends roll back to both. The customer has one hundred dollars.
4. A crash after the line: the log says commit, so both databases must commit.
5. A crash between the two commits: wallets is final, and payouts still keeps its promise.
6. The coordinator starts again, reads the line, and sends the second commit.
7. When the coordinator is back, both sides get the same end. No payment stays half done.

### 22. The coordinator stops

**Picture:** The two boxes with the prepared blocks. The line is in the log, and then the coordinator goes dark. No commit arrives. Two questions stand at wallets, each with a cross: commit alone, roll back alone.

1. Now the hard case: the coordinator writes its line, and then its computer stops.
2. The two databases said yes, but the word commit does not arrive.
3. Wallets cannot commit alone, because it does not know if payouts said yes.
4. It cannot roll back alone: the log can say commit, and wallets cannot read that log.
5. So it waits, and it keeps its lock. This state has a name: in doubt.

### 23. The next payment waits

**Picture:** A SQL console: the update for a coffee, a clock that runs to 10 seconds, the real error. Then the restart, and the list with the two prepared changes that are still there.

1. The lock has a price. The same customer buys a coffee for five dollars.
2. This payment needs the same row, so it waits.
3. Max set a limit of ten seconds for this wait. Then the payment stops with an error: lock timeout.
4. A restart of the database does not help: the prepared changes and their locks stay.
5. So one stopped program blocks others, and only its log shows the right end.

### 24. The log ends the doubt

**Picture:** The coordinator is back. Four questions with answers and ticks: what does the log say, what do the databases do, where is the money, who can go on. At the end the pull request is merged, the first customer gets her $30.00, and the issue is closed.

1. The coordinator starts again. It reads its log, and asks each database for its prepared changes.
2. It finds the line of this payment, and the line says commit.
3. So it sends commit to the two databases, and each one finishes its change.
4. The café has its thirty dollars, the wallet has seventy, and the locks are gone.
5. Without a line in the log, it sends roll back, and the wallet keeps its one hundred.
6. The team merges the new code. Max sends the first customer her money back, and closes the issue.

### 25. All parts in one picture

**Picture:** The map with three fields: promise, decide, finish. In the first field the two databases, each with its log and its lock. In the second one the coordinator and its log. In the third one the two new numbers and the open locks. Each field lights up at its sentence.

1. All parts fit into one picture, with three fields: promise, decide, finish.
2. Promise: each database locks the row, writes the change into its log, and answers yes.
3. Decide: the coordinator writes one line into its own log.
4. Finish: each database commits, shows the new number, and opens the lock.
5. A crash can stop each program, but the promises and the decision stay on the disks.

### 26. Where you meet it

**Picture:** Three places: a Java service with a transaction manager between a database and a queue, the setting in the SQL console with a zero, and one database on many machines.

1. You do not often write a coordinator by hand.
2. In Java, a library does this job. Its name is transaction manager.
3. It uses XA, a standard for prepare and commit that many products know.
4. So a database and a message program can save the same customer order: both, or none.
5. In PostgreSQL, one setting shows if your server can do it. Zero means no.
6. Some databases keep their data on many machines, and they run two-phase commit inside.

### 27. When to use it

**Picture:** Three questions from top to bottom, and what to do for each one at the right: a normal transaction, two-phase commit, a saga.

1. Ask three questions first.
2. Is all the data in one database? Then one normal transaction is enough.
3. Is the data in two or more places, and can each one prepare? Then use two-phase commit.
4. Is one side a web service, such as a card company? Most of them have no prepare command.
5. Then use a saga: each step commits alone, and a refund repairs a failed payment.
6. A saga locks nothing for long, but a payment can stay half done until the refund comes.

### 28. Dos and don’ts

**Picture:** Two columns: three things to do, three things not to do, each with its reason.

1. A few rules keep two-phase commit safe.
2. Keep the log on a disk that stays, because without it nobody knows the decision.
3. Set an alarm for a prepared change older than one minute. A good payment needs only milliseconds.
4. Let the coordinator read its log before it takes new work, because old locks block new payments.
5. Do not roll back a prepared change by hand before you read the log. It can say commit.
6. Do not call a slow service while a change is prepared, because the rows stay locked.
7. And do not use it inside one database, because one normal transaction is enough there.

### 29. The café again, and your turn

**Picture:** The café of the opening. The connection to payouts breaks again, but now wallets has only a prepared change, and the log has no line. Roll back, the balance is $100.00, and the message is true. Then the query for the own database.

1. Back to the café. The customer pays for her lunch, and the connection breaks again.
2. But now, wallets has only a prepared change, and the log of the coordinator has no line.
3. So the coordinator sends roll back, and she still has one hundred dollars.
4. The app says: payment failed. This time it is true, and she pays one time, with her card.
5. Now open your own PostgreSQL database, and ask for its prepared transactions with this query.
6. An empty list is a good answer. If you see an old one, read the log of its coordinator first.
