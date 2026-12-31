# Two-phase commit: one payment, two databases: storyboard

**Claim:** Each database promises first, then one written line decides, and only then does each database commit. So a payment happens in full, or not at all.

**The idea:** A travel agent books a plane seat and a hotel room for one trip. The agent asks each side to hold its part, writes one line in the office book, and only then confirms the two. A payment across two databases has the same problem and the same solution.

| Real thing | In the story |
|---|---|
| The coordinator (the payment service) | The travel agent |
| The database wallets | The airline |
| The database payouts | The hotel |
| Prepare, and the yes vote | "Can you hold it?" and "Yes" |
| The locked row | The held mark on the seat, and on the room key |
| The COMMIT line in the decision log | The line in the office book |
| Commit prepared | "Please confirm" |
| Recovery after a crash | A colleague who opens the book |

## Where the comparison stops

1. A real hotel lets the room go after a day. A database keeps its lock until the coordinator comes back. Step 12 says so.
2. A hotel can break its word. A database that voted yes cannot.

## Steps

| Step | Title | View | About |
|---|---|---|---|
| 1 | One payment, two databases | Software | 20 s |
| 2 | A crash loses the money | Software | 19 s |
| 3 | A trip has the same problem | Analogy, then both | 22 s |
| 4 | One after the other is a risk | Analogy | 14 s |
| 5 | First, each side holds its part | Analogy | 23 s |
| 6 | Then one line decides | Analogy | 18 s |
| 7 | One no stops the trip | Analogy | 18 s |
| 8 | The same trip in the software | Software | 28 s |
| 9 | Its name is two-phase commit | Both | 19 s |
| 10 | The real commands in PostgreSQL | Software, real code | 22 s |
| 11 | The agent does not come back | Analogy | 25 s |
| 12 | A database waits without an end | Software | 24 s |
| 13 | When to use it | Software | 22 s |
| 14 | The whole picture | Both | 19 s |

Total: about 4:53.

### 1. One payment, two databases

**Picture:** Nina with her phone at the left. The payment service beside her. Then the two databases at the right, one at a time.

1. Nina pays thirty euros for lunch at a café.
2. Her phone sends the payment to a program: the payment service.
3. Her money is in one database, with the name wallets.
4. The money of the café is in another database, with the name payouts.
5. So one payment must change two databases.

### 2. A crash loses the money

**Picture:** The same places. The first commit turns green, the second line breaks. The two balances show the real result.

1. The payment service takes thirty from Nina, and it commits.
2. To commit means to make a change final.
3. Then it adds thirty for the café.
4. But the connection breaks before the second commit.
5. Nina paid, and the café got nothing.
6. No database shows an error.

### 3. A trip has the same problem

**Picture:** The travel agency at the left, then the airline and the hotel at the right. Each real part gets its name card on the object.

1. Nina also plans a trip to the sea.
2. She needs a seat on a plane and a room in a hotel.
3. One without the other does not help her.
4. So she asks a travel agent to book the two.
5. The travel agent is like the payment service.
6. The airline and the hotel are like the two databases.

### 4. One after the other is a risk

**Picture:** The agent buys the seat. Then the hotel is full.

1. The agent can buy the seat first, and then call the hotel.
2. But the hotel can be full.
3. Then Nina has a seat and no room.
4. And many plane tickets have no refund.

### 5. First, each side holds its part

**Picture:** Two calls. The seat turns to held, then the key.

1. So a good agent buys nothing at first.
2. The agent calls the airline: can you hold one seat?
3. The airline says yes, and it marks the seat as held.
4. Then the agent asks the hotel to hold one room.
5. The hotel says yes, and it marks the key as held.
6. Now nobody else can take the seat or the room.

### 6. Then one line decides

**Picture:** The office book opens large. One line is written. Then two calls, and the two marks turn green.

1. The agent has two yes answers.
2. Now the agent writes one line in the office book: Nina, confirmed.
3. This line is the decision, and nobody takes it back.
4. Then the agent calls the airline and the hotel: please confirm.
5. Each side makes its part final.

### 7. One no stops the trip

**Picture:** The hotel says no. The book stays empty, and the seat is free again.

1. On another day, the hotel is full, and it says no.
2. The agent writes no line in the book.
3. The agent calls the airline: please free the seat.
4. Nina has no trip, but she also lost no money.
5. So she gets all of it, or nothing.

### 8. The same trip in the software

**Picture:** The same places as in the agency. Prepare, vote, prepare, vote, the log line, commit, commit.

1. Now do the same with the payment.
2. The payment service is the coordinator: it leads the work.
3. It asks the database wallets to prepare.
4. Wallets saves the change on disk, keeps the row locked, and votes yes.
5. Payouts does the same, and it votes yes too.
6. The coordinator has a log, and a log is a file on disk.
7. It writes one line there: commit.
8. Then it tells each database to commit.

### 9. Its name is two-phase commit

**Picture:** A time line with two phases. Between them stands the one log line, with the office book above it.

1. This method has a name: two-phase commit.
2. Phase one is prepare: each side makes a promise.
3. Phase two is commit: each side keeps its promise.
4. Between the two phases is one line in the log.
5. That line is the commit point: after it, the payment is final.

### 10. The real commands in PostgreSQL

**Picture:** The real commands of the lesson, and the balance that each read shows.

1. PostgreSQL has a command for each phase.
2. Nina has one hundred euros, and the table counts them in cents.
3. The update takes thirty euros, and prepare transaction is the yes vote.
4. The change waits on disk, so a read still shows one hundred euros.
5. Commit prepared makes the change final.
6. Now the same read shows seventy euros.

### 11. The agent does not come back

**Picture:** The agent is gone after the two yes answers. The two held marks stay. A colleague opens the book.

1. Now the agent gets ill, right after the two yes answers.
2. The airline and the hotel wait, and they hold the seat and the room.
3. The airline cannot decide alone, because it cannot see the book.
4. Then a colleague comes and opens the book.
5. If the line is there, the colleague confirms the seat and the room.
6. If the line is not there, the colleague frees the two.

### 12. A database waits without an end

**Picture:** The coordinator is down. Two locks stay. The next payment fails with the real error. Then the log is read.

1. In software, this state has the name in doubt.
2. A real hotel frees the room after a day.
3. But a database keeps its lock, also after a restart.
4. In our test, the next payment from the same wallet failed.
5. It waited for the lock, and its time ran out.
6. When the coordinator starts again, it reads its log, and it commits or cancels.

### 13. When to use it

**Picture:** A table with two columns that fills with the voice: two-phase commit, and a saga.

1. Two-phase commit has a price: the rows stay locked until the second phase ends.
2. It also needs a database that can prepare, on each side.
3. Many separate services cannot do that.
4. They use a saga: each side commits alone, and a refund repairs a failure.
5. A saga locks nothing for long, but people can see a half payment.

### 14. The whole picture

**Picture:** The three rooms with the three rules, one at a time. Then the one command to run now.

1. So remember three things.
2. First, each side makes a promise.
3. Then one written line decides.
4. And only then does each side commit.
5. Now ask your own database for old prepared transactions.
6. If you find one, read the log of the coordinator before you change it.
