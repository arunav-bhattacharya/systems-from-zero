# Joins: storyboard

**Claim:** A join gives one row for each pair. To find rows with no partner, use NOT EXISTS, and never NOT IN on a column that can be empty.

**The idea:** Zoe asks for all customers who have not paid since April, and the list has zero names. Four hundred customers left. The party with guests and coats shows the cause one time, in steps 3 and 4: one coat with a wet paper, and a careful helper who names nobody. Then Zoe takes four customers and six payments and builds it from the ground: every pair, the join, the number of rows, the row with no partner, the left join, the condition in ON, EXISTS and NOT EXISTS. After it she goes back to her first question, finds the empty value in the list, and repairs the real one.

| Real thing | In the story |
|---|---|
| The table customers | The guests |
| The table payments | The coats |
| The customer number in a payment | The number on the coat |
| The payment with no account | The coat with the wet paper |
| NOT IN | The careful helper, who names nobody |

## Where the comparison stops

1. At a party, a person says at once that the wet paper does not matter for guest four, because all others took their coats. A database does not guess: with an empty value, the answer of NOT IN is unknown.
2. The shop, the names and the letter are examples. Each output on a screen is from a real run with PostgreSQL 18.7 on Linux (brief/runs/sql-03/film.log), also the numbers 400 and 0 with 10,000 customers.
3. Step 21 draws the hash table with a few places. A real one has many more, and two numbers can share a place.

## Steps

| Step | Title | View | About |
|---|---|---|---|
| 1 | A list with zero names |  | 41 s |
| 2 | One customer who left |  | 35 s |
| 3 | Guests and coats |  | 28 s |
| 4 | The coat that nobody can read |  | 26 s |
| 5 | Two small tables |  | 37 s |
| 6 | Every pair |  | 27 s |
| 7 | What is a join? |  | 39 s |
| 8 | How many rows? |  | 27 s |
| 9 | The row with no partner |  | 21 s |
| 10 | The left join |  | 32 s |
| 11 | Since April |  | 26 s |
| 12 | First the join, then the filter |  | 29 s |
| 13 | The condition goes into the join |  | 34 s |
| 14 | Is there one? |  | 26 s |
| 15 | And if there is none? |  | 26 s |
| 16 | Back to the first question |  | 28 s |
| 17 | What is in the list? |  | 21 s |
| 18 | The question, word by word |  | 41 s |
| 19 | Why not exists is safe |  | 29 s |
| 20 | Ten thousand customers |  | 29 s |
| 21 | What the database does |  | 36 s |
| 22 | Four answers, one picture |  | 26 s |
| 23 | When something simpler is enough |  | 29 s |
| 24 | Dos and don'ts |  | 36 s |
| 25 | The letter again, and your turn |  | 29 s |

Total: about 12:38.

### 1. A list with zero names

**Picture:** Zoe at her desk in an office, with a screen. On it: the query for customers with no payment since April, and the answer, 0 names. The team is happy. Behind the scene: a zip fastener from the front, half closed. Teeth on the left meet teeth on the right. Four teeth on the left find no partner and fall out at the bottom, in red. At the title, the four teeth lie in a small tray under the zip, in green, each one with an empty place beside it.

1. Zoe wants to write a letter to each customer who has not paid since April.
2. She asks the database for the list, and the list has zero names.
3. So her team believes that all customers still buy. In truth, four hundred of them left.
4. No error came. A list with zero names looks like good news, so nobody asked a question.
5. The cause is one payment: somebody paid with no account, so its customer number is empty.
6. The topic is joins: how a database puts two tables together, and keeps the rows with no partner.
7. In this video, you count the rows of a join, and you find the customers who did not pay.

### 2. One customer who left

**Picture:** Zoe's console, the SQL console of the shop database. The full NOT IN query, its first line typed, the rest appears. Output: (0 rows). Beside it, the page of one customer, Lena, last seen in January, no payments. A red cross at the 0 rows.

1. Zoe is a developer in a company that runs the payments of an online shop.
2. She sends her question again, and the answer is the same: zero rows.
3. But Zoe knows one customer who left. Her name is Lena, and she never paid anything.
4. Lena must be on the list, and she is not there. So the list is wrong.
5. The question reads well: give me each customer who is not in the payments since April.
6. Zoe cannot see the fault in it. So she starts small, with a few rows that she can count.

### 3. Guests and coats

**Picture:** The cloakroom of a party in soft 3D. Four guests with the numbers 1 to 4 stand at the left. Coats hang at the right, each one with a number on a paper. Guest 3 has three coats (his own and two for friends in his car). Guest 4 has no coat.

1. Think of a party with four guests. They have the numbers one to four.
2. Their coats hang in another room. A coat has a paper with the number of its guest.
3. The numbers bring a coat and its guest together.
4. Guest three also brought the coats of two friends, so his number hangs there three times.
5. Guest four came with no coat. She is still a guest, and she stands on the list of guests.

### 4. The coat that nobody can read

**Picture:** One coat comes near. Its paper is wet, and no number can be read: a grey mark. The helper of the cloakroom looks at guest 4, then at this coat. A speech card: I do not know.

1. One more coat hangs there, and its paper is wet. Nobody can read its number.
2. Now somebody asks the helper: which guests have no coat here?
3. A careful helper looks at guest four, and then at the wet paper.
4. He thinks: perhaps this coat is hers. So he does not name her, and he names nobody else.
5. Remember this helper. Later, the database thinks in the same way.

### 5. Two small tables

**Picture:** Two tables side by side, drawn as the console prints them. Customers: 1 Asha, 2 Ben, 3 Farid, 4 Lena. Payments with four columns: id, customer_id, amount, paid_on, six rows. The empty customer_id of payment 6 is a grey ∅. Ben's date, 2026-03-02, is before April.

1. Zoe makes a small database, with four customers and six payments.
2. In the table of customers, each row has a number and a name.
3. Each payment has its own number, the number of the customer who paid, an amount, and a day.
4. Farid has three payments. Ben paid only one time, in March.
5. Payment six has no customer: somebody paid with no account. So its customer number is empty.
6. An empty field has the name null. It means: the value is not known.
7. Lena and Ben did not pay since April. So the right answer has two names.

### 6. Every pair

**Picture:** The four customers stand as rows at the left, the six payments as columns at the top: a grid of 4 by 6 cells. The cells fill one after the other. A counter goes to 24. In the cell Asha and payment 2: 1 and 2, no.

1. First she asks: who paid, and how much? The name and the amount are in two tables.
2. How can one do this by hand? Take the first customer, and hold her beside each payment.
3. Then take the next customer, and do the same.
4. Four customers and six payments make four times six, so twenty-four pairs.
5. Most pairs make no sense. Asha has number one, and this payment belongs to customer two.

### 7. What is a join?

**Picture:** The same grid. The rule comes above it: customers.id = payments.customer_id. Only the cells with the same number stay, in green: 1 for Asha, 1 for Ben, 3 for Farid. 19 cells turn pale. The column of payment 6 and the row of Lena stay empty. Then the console with the real query and its five rows.

1. So keep only the pairs in which the two numbers are the same.
2. Asha keeps one pair, Ben keeps one, and Farid keeps three. Together, this is five.
3. This is called a join: all pairs of rows for which a condition is true.
4. In SQL, the word join names the second table, and the word on gives the condition.
5. In the query, c is a short name for customers, and p is a short name for payments.
6. Zoe runs it, and the database gives the same five rows.
7. A real database often has a faster way than to try each pair. But its answer is the same.

### 8. How many rows?

**Picture:** The five rows of the output as cards. Farid stands on three of them, blue. Beside it a small calculation: 1 + 1 + 3 + 0 = 5. Then a pile of letters: three letters to Farid, with a red cross.

1. Look at the names in the answer. Farid comes three times, because he has three pairs.
2. So a join can copy a row. It gives one row for each pair, not for each customer.
3. With one letter for each row, Farid gets three letters.
4. So count the pairs before you run a join: one, one, three and zero make five.
5. If the database gives another number, you did not understand your data yet.

### 9. The row with no partner

**Picture:** The four customers again, with lines to their payments. Lena has no line: she turns pale and falls out of the picture, red. In the same way payment 6 falls out at the other side.

1. And where is Lena? She has no payment, so she has no pair.
2. A join gives only pairs, so Lena is not in the answer.
3. Payment six is not there too, because its customer number is empty.
4. For most questions this is right. But Zoe looks for exactly the people with no pair.

### 10. The left join

**Picture:** The console. Typed: the query with LEFT JOIN. The output with six rows. The last row: Lena, ∅, ∅, in green. In the picture of the lines, Lena comes back with an empty place beside her.

1. So Zoe needs a join that keeps each customer, also the ones with no pair.
2. This is the left join. The left table is the one that she names first: customers.
3. Each pair comes as before. Then each left row with no pair comes one time.
4. The columns of the payment are empty in this row, so they are null.
5. Now there are six rows, and Lena is one of them.
6. An empty payment beside a name means: no payment was found for this customer.

### 11. Since April

**Picture:** The console. The line WHERE p.paid_on >= '2026-04-01' comes to the left join. The output has four rows: Asha, Farid, Farid, Farid. Ben and Lena are gone, two red gaps.

1. But Zoe wants only the payments since April. So she adds a filter with the word where.
2. The filter says: the day of the payment is the first of April or later.
3. Ben paid in March, so she expects his name with an empty place, like Lena.
4. But now both names are gone. Only Asha and Farid are left.
5. The left join had kept Lena. Who took her away again?

### 12. First the join, then the filter

**Picture:** A line with two stations. Station 1, LEFT JOIN: six rows come out. Station 2, WHERE: each row goes through a gate. Ben, 2026-03-02: no. Lena, ∅: a question mark, unknown, and the gate stays closed. Four rows pass.

1. The meaning has an order: first the join, and then the filter on the finished rows.
2. Ben's row has a day in March. March is not April or later, so the row goes away.
3. Lena's row has no day at all. Is an empty day later than April? Nobody knows.
4. So the answer is not yes, and it is not no. It is unknown.
5. Where keeps a row only if the answer is yes. So Lena goes away too.

### 13. The condition goes into the join

**Picture:** The same two stations, but the April condition moves from the gate into station 1, beside the word ON. The console with the new query and six rows: Ben and Lena with ∅, in green. Then the short question WHERE p.id IS NULL: two names.

1. The cure is small: the condition moves from the filter into the join, behind the word on.
2. Now it is a part of the question: which payments are a partner for this customer?
3. The payment of March is not a partner, so Ben has no pair. He stays, with an empty place.
4. On decides what a pair is. Where throws finished rows away.
5. To get only the names with an empty place, Zoe asks for rows with no payment number.
6. And there they are: Ben and Lena. The list is right.

### 14. Is there one?

**Picture:** Farid with his three payments. A finger goes to the first one, and stops: yes. The other two stay pale. The console: the query with EXISTS, two rows: Asha, Farid.

1. The list is right, but the way was long. Zoe never needed the payments, only a yes or a no.
2. So she asks for each customer: is there a payment since April?
3. For Farid, the first payment is enough. The answer is yes, and nobody must look at the others.
4. In SQL, this question has the word exists.
5. It copies no row, so Farid comes only one time.

### 15. And if there is none?

**Picture:** The console. Typed: the query with NOT EXISTS. Output: Ben, Lena, in green. Beside it the four customers with a tick or an empty place: Asha yes, Ben none, Farid yes, Lena none.

1. Now turn the question round: is there no payment since April?
2. In SQL, this is not exists. The database looks for a partner, and keeps the name if it finds none.
3. Asha has one, so she goes. Ben has none since April, so he stays.
4. Farid has three, so he goes. Lena has none, so she stays.
5. Two names, in one short question. This is the list for the letter.

### 16. Back to the first question

**Picture:** The console with the first query, now on the small tables: NOT IN with the subquery, and 0 rows. Then the same question with a fixed list, NOT IN (1, 3): Ben, Lena.

1. But why did the first question give zero names? Zoe runs it on her small tables.
2. Zero rows again. Good: now she can find the cause in six payments.
3. The question has two parts. The inner part gives a list of customer numbers.
4. The outer part keeps each customer whose number is not in this list.
5. Zoe writes the list by hand: one and three. Now the answer is Ben and Lena. So the idea works.

### 17. What is in the list?

**Picture:** The console: the inner query alone. Its output: 1, 3, 3, 3, ∅. The ∅ gets a red ring. Then the hand-made list with a third value: NOT IN (1, 3, NULL), and 0 rows, with a red cross.

1. Then she runs only the inner part, to see the real list.
2. One, three, three, three, and then an empty line. This is the payment with no account.
3. Zoe adds one empty value to her own list: one, three, null.
4. And the answer is zero rows. One empty value made the full list of names empty.

### 18. The question, word by word

**Picture:** Lena, number 4, stands before three doors: 4 is not 1: true, green. 4 is not 3: true, green. 4 is not ∅: unknown, grey. Under them the sum of the three: unknown. The helper from the party looks out from behind the third door. Then Asha: 1 is not 1: false.

1. Take Lena. Her number is four. Is four not in the list?
2. The database asks three small questions. Four is not one: true. Four is not three: true.
3. Four is not the empty value: unknown. Perhaps Lena made this payment, and nobody can say.
4. All three must be true. None is false, but one is unknown, so the full answer is unknown.
5. And where keeps only true, so Lena goes away. For Ben, it is the same.
6. For Asha and Farid, the answer is false: their numbers are in the list. So no name is left.
7. This is the careful helper of the party. He names nobody, because of one wet paper.

### 19. Why not exists is safe

**Picture:** Two cards side by side. Left, NOT IN: Is 4 different from each value? ∅ stops it, grey. Right, NOT EXISTS: Do you find a payment with the number 4? Six payments go by, no one turns green, the answer is a clear no, and Lena stays, green.

1. Why does the other question not have this fault? It asks for something else.
2. Not in asks: is this number different from each value? An empty value has no answer to this.
3. Not exists asks: did you find a payment for which the condition is true?
4. For the payment with no account, the condition is unknown. It is not true, so it does not count.
5. Nothing was found for Lena. This is a clear answer, so her name stays.

### 20. Ten thousand customers

**Picture:** The console on the large tables. First run: 400. Then INSERT of one payment with no account: 30001, ∅, 12. Second run of the same query: 0, red. Then NOT EXISTS: 400, green. Beside it the two numbers as cards.

1. Now Zoe makes larger tables: ten thousand customers and thirty thousand payments.
2. Nine thousand six hundred customers paid since April, so four hundred names must come.
3. Not in gives four hundred. So in the test, all is right.
4. Then she adds one single payment with no account, and asks the same question again.
5. Zero. And not exists still gives four hundred.
6. In the real shop, somebody also paid with no account. So the same fault came there.

### 21. What the database does

**Picture:** The plan of the NOT EXISTS query in the console: Hash Anti Join, blue, with its two inputs. At the left it becomes a picture: the payments go one time into a box with numbered places, then each customer looks at only one place.

1. Ten thousand customers times thirty thousand payments: must it try three hundred million pairs?
2. The word explain shows its plan: the steps that it will take.
3. Here it says hash anti join. An anti join is our question: keep the rows with no partner.
4. It puts the payments one time into a hash table in memory. The customer number gives the place.
5. Then each customer looks at one place only. No payment with this number? Then the name stays.
6. For not in, the plan has no join at all, because the database must watch for the empty value.

### 22. Four answers, one picture

**Picture:** One map. In the middle the four customers and the six payments with their lines. Around it four cards, each with its rows lit: join: 5 pairs. Left join: 6 rows, Lena with an empty place. Exists: Asha, Ben, Farid, one time each. Not exists: Lena. No April condition here, and a small note says so.

1. Here are the four questions in one picture, with the same rows, and with all payments of the year.
2. Join gives each pair: five rows. Farid is there three times.
3. Left join gives each pair, and also each customer with no pair: six rows.
4. Exists gives each customer with a payment, one time: Asha, Ben and Farid.
5. Not exists gives each customer with no payment: only Lena.

### 23. When something simpler is enough

**Picture:** A table with three rows: what you want, what you take. A name for a payment: join. Each customer, with or without a payment: left join. Only yes or no: exists, not exists. Then one card: a fixed list, NOT IN ('failed', 'pending'), green tick.

1. Which one do you take? Ask first what one row of your answer is.
2. One row is one payment with the name of its customer: take a join.
3. One row is one payment, and customers with no payment must stay too: take a left join.
4. One row is one customer, and you need only yes or no: take exists or not exists.
5. And not in? It is fine for a short list that you typed yourself, with no empty value.

### 24. Dos and don'ts

**Picture:** The board with the dos and the don'ts. Do: count the pairs first. Do: condition of the right table into ON. Do: NOT EXISTS for no partner. Don't: NOT IN with a subquery. Don't: DISTINCT to hide copies. Don't: trust 0 rows.

1. Do count the pairs before you run a join, because one customer can come three times.
2. Do put a condition on the second table behind on, because where removes the empty rows.
3. Do use not exists for rows with no partner, because an empty value cannot break it.
4. Do not use not in with a question inside, because one empty value is enough for zero rows.
5. Do not hide the copies with the word distinct. First find out why they are there.
6. And do not trust an answer with zero rows. Look for one name that you know.

### 25. The letter again, and your turn

**Picture:** Zoe at her desk again. The screen: 400 names, in green. The letters go out, and one goes to Lena. Then the closed zip with the small tray under it. At the end a card: Your turn: search your code for NOT IN (SELECT.

1. Zoe takes not exists for her question, and the list has four hundred names.
2. One of them is Lena. She gets her letter today.
3. A join is like a zip: it holds the pairs. You must ask for the teeth with no partner.
4. Now it is your turn. Search your code for the words not in, with a select behind them.
5. Can this column be empty? Then count the rows with not exists, and compare the two numbers.
