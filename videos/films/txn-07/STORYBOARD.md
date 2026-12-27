# Two-phase commit: storyboard

**Claim:** Each database first promises that it can commit. One line in a log decides. Only then does each database commit, so in the end both have the change, or none has it.

**The idea:** A customer pays 30 dollars for lunch with a wallet app. The app says that the payment failed, but the money is gone from the wallet, and the café did not get it. Max, a developer, finds two commits with a broken connection between them. The sale of a house at a lawyer shows the cure one time, in steps 3 and 4. After that, the film stays with the payment: prepare, the line in the log, commit, a crash, and the recovery.

| Real thing | In the story |
|---|---|
| The coordinator (the payment service) | The lawyer |
| The two databases | The buyer and the seller |
| The prepared changes | The check and the key on the desk |
| The COMMIT line in the log | The signed line in the register |
| Commit on each database | The seller gets the check, the buyer gets the key |

## Where the comparison stops

1. A lawyer can call the buyer and the seller. A database in doubt has nobody to ask: it waits, with its lock, until the coordinator comes back. Steps 11 and 12 show it.
2. The names, the amounts and the issue are examples. The log lines, the SQL outputs and the wait of 10 seconds are from real runs with PostgreSQL 18 on our computer.

## Steps

| Step | Title | View | About |
|---|---|---|---|
| 1 | The payment that failed, and the money that went |  | 37 s |
| 2 | Half a payment |  | 37 s |
| 3 | Who gives first? |  | 20 s |
| 4 | Two promises, then one signature |  | 28 s |
| 5 | What each part means |  | 26 s |
| 6 | Phase one: prepare |  | 32 s |
| 7 | One line decides |  | 30 s |
| 8 | One no stops the payment |  | 29 s |
| 9 | The commands in PostgreSQL |  | 35 s |
| 10 | The same order in code |  | 22 s |
| 11 | The coordinator stops |  | 26 s |
| 12 | The next payment waits |  | 26 s |
| 13 | The log ends the doubt |  | 33 s |
| 14 | Where you meet it |  | 25 s |
| 15 | When to use it |  | 31 s |
| 16 | Dos and don’ts |  | 36 s |
| 17 | The whole picture, and your turn |  | 25 s |

Total: about 8:18.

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

**Picture:** Max, the issue on GitHub, the log of the payment service in a black terminal. Then the two balances, one from each database: $70.00 and $0.00.

1. Max is a developer, and his team builds this wallet app.
2. He gets an issue: the payment failed, but the wallet has thirty dollars less.
3. In the log of the service, he sees two lines: wallets committed, and then payouts failed.
4. To commit means: the database makes a change final.
5. So the wallet has seventy dollars in place of one hundred, and the café has zero.
6. Each database did its own work right, but the payment is only half done.
7. A second try can fail too, and the program can stop before it. So Max needs a better plan.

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

### 5. What each part means

**Picture:** A table with two columns, the sale and the payment. One row comes for each sentence.

1. Now Max plans the same payment again, in the way of the lawyer.
2. The payment service is the lawyer. In this job, its name is coordinator.
3. The two databases are the buyer and the seller.
4. The check and the key on the desk are the prepared changes: saved, but not final.
5. And the signed line is one line in a file of the coordinator, its own log: commit.

### 6. Phase one: prepare

**Picture:** The coordinator in the middle, and a glass box at each side: wallets and payouts. A block with the change drops into each box and stays violet: prepared. A lock closes on the row. A yes goes back from each side.

1. In phase one, the coordinator sends each database its change, and then the word prepare.
2. The wallets database writes the change to its disk, but nobody can see it yet.
3. The change also locks the row of this customer, so no other payment can change it.
4. Then it answers yes. This yes is a promise: I can commit, also after a crash.
5. The payouts database does the same, and it answers yes too.
6. Nothing is final at this moment, but each database is ready.

### 7. One line decides

**Picture:** The same two boxes. The log of the coordinator opens in the middle, and one line is written: txf-1 COMMIT. Then the word commit goes to each side, the two blocks turn green, and the locks open.

1. The coordinator has two yes answers, so it writes one line into its log: commit.
2. It waits until this line is safe on the disk.
3. This is the commit point: from now on, the payment happens, also if a program stops.
4. In phase two, the coordinator tells each database to commit.
5. Each database makes its change final, shows it to everybody, and opens its lock.
6. Prepare first, then commit: these are the two phases, so the name is two-phase commit.

### 8. One no stops the payment

**Picture:** The same two boxes. The right one refuses the block: the account of the café is closed. The log stays empty. The block at the left goes out of its box, and the balance is $100.00.

1. What if one database cannot save its change?
2. For example, the café closed its account, so payouts refuses the new entry.
3. Then payouts answers no, and the coordinator writes no line into its log.
4. It tells wallets to roll back: to remove the prepared change.
5. The wallet still has one hundred dollars, and no row is locked.
6. In phase one, no answer counts as a no too. The rule is short: no line, no payment.

### 9. The commands in PostgreSQL

**Picture:** Two SQL consoles, one for each database, with the real commands and the real output.

1. PostgreSQL has a command for each phase. The feature is off by default, so Max turns it on first.
2. He starts a transaction, a group of changes that belong together, and takes thirty dollars out.
3. Then he writes prepare transaction, with a name: the id of the payment, and the database.
4. He reads the balance. It still shows one hundred dollars, because the change is not final.
5. He does the same in payouts, and then a system view lists the two prepared changes.
6. Now he writes commit prepared in each database, and the wallet has seventy dollars.

### 10. The same order in code

**Picture:** The editor with the Kotlin code of the coordinator, eight lines. At the right three cards: prepare, the line, commit.

1. In the payment service, this is a short piece of Kotlin.
2. First, prepare on each database. If one fails, roll back, and stop.
3. Then write the line, and wait until the disk has it.
4. Only then, commit on each database.
5. The order protects the payment: the line must be on the disk before the first commit.

### 11. The coordinator stops

**Picture:** The two boxes with the prepared blocks. The line is in the log, and then the coordinator goes dark. No commit arrives. Two questions stand at wallets, each with a cross: commit alone, roll back alone.

1. Now the hard case: the coordinator writes its line, and then its computer stops.
2. The two databases said yes, but the word commit does not arrive.
3. Wallets cannot commit alone, because it does not know if payouts said yes.
4. It cannot roll back alone: the log can say commit, and wallets cannot read that log.
5. So it waits, and it keeps its lock. This state has a name: in doubt.

### 12. The next payment waits

**Picture:** A SQL console: the update for a coffee, a clock that runs to 10 seconds, the real error. Then the restart, and the list with the two prepared changes that are still there.

1. The lock has a price. The same customer buys a coffee for five dollars.
2. This payment needs the same row, so it waits.
3. The payment has a limit of ten seconds, and then it stops with an error: lock timeout.
4. A restart of the database does not help: the prepared changes and their locks stay.
5. So one stopped program blocks others, and only its log shows the right end.

### 13. The log ends the doubt

**Picture:** The coordinator is back. Four questions with answers and ticks: what does the log say, what do the databases do, where is the money, who can go on. At the end the pull request is merged, the first customer gets her $30.00, and the issue is closed.

1. The coordinator starts again, and its first job is to read its log.
2. It finds the line of this payment, and the line says commit.
3. So it sends commit to the two databases, and each one finishes its change.
4. The café has its thirty dollars, the wallet has seventy, and the locks are gone.
5. Without a line in the log, it sends roll back, and the wallet keeps its one hundred.
6. The team merges the new code. Max sends the first customer her money back, and closes the issue.

### 14. Where you meet it

**Picture:** Three places: a Java service with a transaction manager between a database and a queue, the setting in the SQL console with a zero, and one database on many machines.

1. You do not often write a coordinator by hand.
2. In Java, a library does this job: a transaction manager.
3. It uses the standard XA, so a database and a message queue can agree on one order.
4. In PostgreSQL, one setting shows if your server can do it. Zero means no.
5. Some databases keep their data on many machines, and they run two-phase commit inside.

### 15. When to use it

**Picture:** Three questions from top to bottom, and what to do for each one at the right: a normal transaction, two-phase commit, a saga.

1. Ask three questions first.
2. Is all the data in one database? Then one normal transaction is enough.
3. Can each side prepare, and must all sides commit, or none? Then use two-phase commit.
4. Is one side a web service, such as a card company? Most of them have no prepare command.
5. Then use a saga: each step commits alone, and a refund repairs a failed payment.
6. A saga locks nothing for long, but a payment can stay half done until the refund comes.

### 16. Dos and don’ts

**Picture:** Two columns: three things to do, three things not to do, each with its reason.

1. A few rules keep two-phase commit safe.
2. Keep the log on a disk that stays, because without it nobody knows the decision.
3. Set an alarm for a prepared change that is older than one minute, because it holds a lock.
4. Let the coordinator read its log before it takes new work.
5. Do not roll back a prepared change by hand before you read the log.
6. Do not call a slow service while a change is prepared, because the rows stay locked.
7. And do not use it inside one database, because one normal transaction is enough there.

### 17. The whole picture, and your turn

**Picture:** The two boxes, the coordinator and the log one more time, in the order prepare, line, commit. Under it the query for the own database.

1. Look at the whole way one more time.
2. Each database prepares, and it answers yes.
3. One line in the log decides.
4. Then each database commits, and the payment is complete.
5. Now open your own database, and ask for its prepared transactions with this query.
6. An empty list is a good answer. If you see an old one, read the log of its coordinator first.
