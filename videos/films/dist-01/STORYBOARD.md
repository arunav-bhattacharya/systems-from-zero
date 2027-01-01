# Did he pay or not?: storyboard

**Claim:** No answer does not mean no. So give each payment one key before the first try, and send the same key again.

**The idea:** Frank pays his taxi, and no answer comes. He taps again, and pays two times. Olivia builds the way of a payment on her laptop, with a network that she can break. She makes six cases: on the way there, in the server and on the way back, each time lost or late. The phone sees the same nothing six times, and in four cases the money is gone. A message to a friend shows one time, in steps 10 and 11, why you ask the same question again. Then the film looks at the two hopes that do not help: the receipt of TCP and a longer limit. A key for each payment, saved together with the money, makes a new try harmless. The open payments and the payments of the past get their repair, and at the end Frank taps two times and pays one time.

| Real thing | In the story |
|---|---|
| The request | Your message: tonight, eight o’clock? |
| The server | The friend |
| The answer | His yes |
| The key | The same question again, and not a new date |

## Where the comparison stops

1. The friend understands that two messages mean one dinner. A server sees two requests, and only the key tells it that they are one payment.
2. The small network of the film is a program between the phone and the server, in Docker on one Mac. It takes the connection itself, and then it loses a request or an answer, or keeps it for five seconds. In step 14, the cut is real: the kernel of the server throws away each packet to the phone.
3. In the six cases, the times are 2,001 to 2,009 milliseconds. The limit is the same, and the rest is chance.
4. Case 3 in the test: the program is stopped, the request waits in the kernel, and then the container is killed. If only the program dies and its computer goes on, the phone often gets an error at once: connection reset. This error is unknown too, because the program can die after the payment.
5. Case 4 in the test is a stop of some seconds on purpose. In real life, it comes from a computer with too much work, from a virtual machine that is moved, or from a program that cleans its memory. Another video is about it.
6. In real life, a mobile phone often notices a change of the network and gives an error at once, and not after ten seconds. The app knows as little as after a timeout.
7. Would a real app make this mistake? Many payment services take a key, and some libraries make one by themselves. But such a library makes a key for each call. Each tap is a new call, so it gets a new key. This is the mistake in the film.
8. The loss of ten of one hundred is much higher than in real life, so that one test shows enough cases. With a smaller loss, fewer payments have no answer, and still about half of them are paid.
9. Calculated: 190 with no answer, and 90 of them paid. Measured in one run: 177 and 82. With a new try and no key, 75 were paid two times.
10. In step 15, 50 payments come in each second for 20 seconds. The server needs some time for the 200 that waited, so more than 200 answers can be late.
11. In step 16, the phones try again only one time. After this, 32 still have no answer. With five tries, all have one.
12. The app in step 21 is an example: four tries, two seconds each. Take a limit from the times of your own server. The video about load balancers and time limits shows how.
13. With a card of another bank, the real way goes through a card network with its own messages. They also have a number for each payment and a message to take it back. Here, one bank stands for all of this.
14. In step 21, Frank cancels in the server of Fernpay. Measured in both orders: cancel first, and the late request takes nothing; request first, and the answer is paid. If cancel gets no answer, cash is not safe yet.
15. In step 23, two jobs can work on the same open payment at the same time. In a test with 20 payments, the bank paid each one one time, because both jobs send the same key.
16. The ten minutes until the job cancels are a choice of the company. The app then says: not paid. A new payment after this gets a new key. Some banks have no cancel. Then the payment stays open, and a person asks the bank.
17. In step 25, the nine payments are an example. On a real table, the search needs an index, and the five minutes are a guess. Two people who share one account can really pay two times.
18. In step 25, the forty dollars come out of the account of taxi 88, because it got eighty. The small test moves only the money of Frank.
19. The key 7f3a is short, so that you can read it. A real key is a long random value, for example a UUID. With four signs, two payments soon have the same key.
20. All names, amounts, numbers and the company are invented. All tests ran with PostgreSQL 18.7 and Python 3.14 in Docker on one Mac, 1 January 2027.

## Steps

| Step | Title | View | About |
|---|---|---|---|
| 1 | Did he pay or not? |  | 38 s |
| 2 | Two lines in the log |  | 28 s |
| 3 | Why nobody stopped it |  | 33 s |
| 4 | Three places, six cases |  | 25 s |
| 5 | A network that you can break |  | 28 s |
| 6 | On the way there |  | 21 s |
| 7 | In the server |  | 23 s |
| 8 | On the way back |  | 20 s |
| 9 | Six cases, one silence |  | 28 s |
| 10 | Eight o’clock? |  | 34 s |
| 11 | Ask the same thing again |  | 37 s |
| 12 | Yes, no, unknown |  | 34 s |
| 13 | The receipt |  | 37 s |
| 14 | You hear me, I do not hear you |  | 27 s |
| 15 | A longer limit? |  | 35 s |
| 16 | One thousand payments |  | 33 s |
| 17 | Two times, and nobody tapped |  | 34 s |
| 18 | A key for the payment |  | 34 s |
| 19 | Key and money together |  | 36 s |
| 20 | All six again, with the key |  | 41 s |
| 21 | What the screen says |  | 38 s |
| 22 | The server waits too |  | 36 s |
| 23 | A job each minute |  | 44 s |
| 24 | All parts in one picture |  | 27 s |
| 25 | The payments of the past |  | 36 s |
| 26 | When you need no key |  | 25 s |
| 27 | Dos and don’ts |  | 35 s |
| 28 | Two taps, one payment |  | 36 s |

Total: about 15:04.

### 1. Did he pay or not?

**Picture:** Frank in the hall of the airport, his suitcase beside him, the phone in his hand. Small, behind the window: a taxi with the number 88. His screen, the app Fernpay: “Taxi 88, 40 dollars”, the button “Pay”, a wheel, then “No network”, red. Then the same screen again: “Pay”, a tick, “Paid”. Then a list “today”: taxi 88, 40; taxi 88, 40. Behind the scene: a road tunnel from the side. A small car went in on the left. The right end is empty, and a large red question mark stands over the tunnel. At the fifth sentence, the far end of the tunnel opens for a moment: the car stands there with a tick, and a second car with “paid” is stuck on the way back. Expected: “Paid one time”. Wrong: “Paid two times”. At the title, the car gets a number plate, 7f3a, and at the far end hangs a list with the same number and a tick, green.

1. Frank stands in the airport. His taxi waits outside for its forty dollars.
2. He pays in the app. The wheel turns, and then the app says: no network.
3. Did he pay or not? He does not know it, so he taps again. This time, it works.
4. In the evening, he sees two payments of forty dollars.
5. His first request had arrived. Only the answer got lost on the way back.
6. The topic is partial failure: one part breaks, and the other parts do not know it.
7. In this video, you make a new try harmless, so that one payment never counts two times.

### 2. Two lines in the log

**Picture:** The name card of Olivia, “Fernpay, an app to pay with the phone”. A message on her screen: “Frank: I paid taxi 88 two times!”. Then a phone on the left and a server on the right, one line between them. A blue card goes to the right: “request: 40 dollars to taxi 88”; a green card comes back: “answer: paid”. Then the console “the real server, log”: “14:02:11 paid 40, payment 8005” and “14:02:31 paid 40, payment 8006”. A clock hand goes twenty seconds from the first line to the second. Last, both lines get a small tick, and Olivia a question mark.

1. Olivia is a developer at Fernpay, the company of this app. Frank sent her a message.
2. The phone talks to a server, a computer that works for many phones.
3. It sends a request: pay forty dollars to taxi 88. The server sends an answer: paid.
4. The server also writes what it does into a file, its log. Olivia looks at the day of Frank.
5. She finds two lines, twenty seconds apart. Both say: paid, forty dollars.

### 3. Why nobody stopped it

**Picture:** A line of time from 14:02:11 to 14:02:31. At 14:02:11 the server takes 40 dollars: the account of Frank goes from 200 to 160. The green answer leaves; in the same moment, the phone changes from a mast, “mobile network, address A”, to a wifi sign, “airport, address B”; the answer flies to address A, and nobody is there, red. 14:02:21: “No network”. 14:02:31: the new tap, a new request with no sign that it is the same one; the account goes from 160 to 120. Last, a second day plan with two different taxis, 40 dollars each: taxi 12 in the morning and taxi 30 in the evening, both with a tick.

1. First, the server took the money. Then it sent its answer.
2. In this moment, the phone changed from the mobile network to the wifi of the airport.
3. With the wifi, it got a new address. The answer went to the old one, and nobody was there.
4. After ten seconds, the app gave up, and it said: no network.
5. Then Frank tapped again. For the server, this was a new request, like any other.
6. And two taxis for forty dollars on one day are possible. So no check stopped it.

### 4. Three places, six cases

**Picture:** One line with three places, each one lights up at its word: “on the way there”, “in the server”, “on the way back”. A phone at the left end. Then each place gets two small cards: “lost” (a grey card that falls down) and “late” (a card with a small clock). The calculation: 3 x 2 = 6. The six cards get the numbers 1 to 6, in the order of the way. Last, the tunnel of the opening comes over the full line, and only the phone is still outside, with an empty screen.

1. Olivia asks: where can a request get stuck? She draws its way.
2. First it goes to the server. Then the server works. Then the answer comes back.
3. These are three places. In each one, it can get lost, or it can only be late.
4. Three times two: six cases.
5. The phone stands before all this as before a tunnel. Something goes in, and nothing comes out.

### 5. A network that you can break

**Picture:** The laptop of Olivia, a console “test on a laptop”. Three boxes in a row: “phone”, “network, a small program”, “server”, and behind the server a table “payments”, empty, and the account of Frank: 200. The network box has a small switch: “good, lose, hold for 5 s”. A clock at the phone: 2 s, with the name “timeout”. Then the switch is on “good”, and the real lines: curl -m 2 ... pay 40 to taxi 88; paid, payment 8001. One row comes into the table: 8001, frank, taxi 88, 40, paid. The account: 160.

1. She builds the way on her laptop: a phone, a server, and a small program between them.
2. This program plays the network. It can lose a request, or keep it for five seconds.
3. Behind the server is a table with one row for each payment.
4. The phone waits two seconds for its answer. Such a limit is called a timeout.
5. First, the network is good. The answer comes at once: paid. The table has one row.

### 6. On the way there

**Picture:** The same three boxes, the table empty again, the account 200. Case 1: the switch on “lose the request”; the blue card falls down in the network. Console “the phone”: curl: (28) Operation timed out after 2005 milliseconds with 0 bytes received. The table: 0 rows; the log of the server: empty. Case 2: the switch on “hold for 5 s”; the blue card waits in the network, beside a clock. The phone: the same line, 2001 milliseconds; the table: 0 rows. Then the clock goes on to six more seconds; the card goes into the server, one row comes, and the account goes to 160; the phone is dark.

1. Case one: the request gets lost on its way. After two seconds, the phone gives up.
2. Timed out, zero bytes received. And the table has no payment.
3. Case two: the request is only late. The phone shows the same words.
4. The table is empty too, at this moment. But six seconds later, the payment is there.

### 7. In the server

**Picture:** The same three boxes, a new start: table empty, account 200. Case 3: the blue card arrives at the server; before it gets to the program, the server goes dark, like a pulled plug. Console “the phone”: the same line (28), 2003 milliseconds. The table: 0 rows, also after six seconds. Case 4: the server does not go dark, but it gets grey and stands still, with a pause sign and a small label “too much work”; the blue card waits before the program. The phone: the same line, 2005 milliseconds; 0 rows. Then the pause sign goes away, the program takes the card, and one row comes: 8001, paid. The account: 160.

1. Case three: the request arrives. But the server loses its power before it does the work.
2. The phone shows the same words again. And this payment never comes.
3. Case four: the program stops, but only for some seconds.
4. The phone gives up. Then the program goes on, and takes the money.
5. It does not know that nobody waits any more.

### 8. On the way back

**Picture:** The same three boxes, a new start. Case 5: the blue card arrives, the server writes the row 8001, the account goes to 160; the green card “paid” falls down in the network. The phone: the same line (28). A small portrait of Frank comes to this case, with the clock 14:02. Case 6: the same, but the green card waits in the network for five seconds; then it comes to the phone, and the phone is dark: the card falls down before it.

1. Case five: the server takes the money, and its answer gets lost. This was the case of Frank.
2. Case six: the answer is only late. It comes after five seconds.
3. But the phone does not listen any more.
4. Both times, the payment was in the table before the phone gave up.

### 9. Six cases, one silence

**Picture:** One table with six rows and three columns, and it fills row by row: “case”, “the phone sees”, “paid?”. 1 there, lost: timed out, no. 2 there, late: timed out, later. 3 server, off: timed out, no. 4 server, stops: timed out, later. 5 back, lost: timed out, yes. 6 back, late: timed out, yes. At the second sentence, the full middle column lights up: six equal cells. Then a counter “when the phone gives up: 2 of 6”, and then “six seconds later: 4 of 6”, red. Last, a hand with a magnifying glass looks into the empty table of case 2, and behind its back the late card comes in.

1. Now she puts all six side by side. The phone sees the same, six times: nothing.
2. And the money? When the phone gives up, it is gone in two cases of six.
3. Six seconds later, it is gone in four of six.
4. So no answer is not a no. In four of these six cases, it was a yes.
5. And a look into the table does not settle it. A late request can still come.

### 10. Eight o’clock?

**Picture:** A kitchen in the evening, soft 3D: you at a table with a phone. On it a message: “Tonight, eight o’clock?”. No message comes back; a clock goes from six to seven. Then three small scenes, each one at its sentence: a message that falls behind a sofa; a friend under a shower, his phone dark on a shelf; the friend writes “Yes!”, and this message falls behind a sofa too. Then your dark phone three times, one beside each scene. Last, the friend alone at a table for two in a restaurant, and you on your sofa, red.

1. Think of a message to a friend: dinner tonight, eight o’clock?
2. An hour goes by, and nothing comes back.
3. It is seven o’clock now. Maybe your message never arrived. Maybe his phone is off.
4. Or maybe he said yes an hour ago, and only his message got lost.
5. On your phone, all three look the same: nothing.
6. Do you think now: so he said no? Then you stay at home, and he sits alone in the restaurant.
7. No. You do not know it, and so you ask again.

### 11. Ask the same thing again

**Picture:** The same kitchen. You write again: “Tonight, eight o’clock?”, the same message, with a blue frame around both. The friend reads it, looks into his calendar: “20:00 dinner” is there already, one entry; he writes “Yes!” again. Then a small wrong picture: “And tomorrow?”, and two entries in the calendar, red. Then the lines between the two worlds: your message = request, the friend = server, his yes = answer, “the same question” = a place that is still empty, with a question mark. Last, a server with closed eyes and two equal cards: “one dinner, or two?”.

1. And what do you write? Not a new date. You ask the same question: tonight, eight o’clock?
2. If the first message was lost, he reads it now for the first time.
3. If he said yes before, he finds the dinner in his calendar, and he says yes again.
4. It is still one dinner, and not two. Nobody books a second table.
5. Your message is the request, your friend is the server, and his yes is the answer.
6. One thing is different. Your friend understands that both messages mean the same dinner.
7. A server does not understand it. Somebody must tell it.

### 12. Yes, no, unknown

**Picture:** Left, a card “inside one program”: a small function with two exits, “a result” and “an error”. Right, a card “over a network”: the same function with a third exit that leads into fog. Then the editor with the old code of the app, four lines: try { answer = send(request) } catch (Timeout e) { show("No network") }. At the word, the line with “No network” gets a red frame; it turns into three signs side by side: “yes”, “no”, “unknown”. Last, the console “the phone”, one line: ConnectionRefusedError: Connection refused, with a green card “sure: nothing went out”.

1. Inside one program, a call has two ends: a result, or an error.
2. Over a network, it has a third end: nothing. One part broke, and the others do not know it.
3. The app of Fernpay had no place for this third end. After a timeout, it said: no network.
4. For Frank, this sounded like: not paid. The right word is unknown.
5. One error is sure. If no connection opens, this try never left the phone.
6. But an earlier try can still be on its way. Then the payment stays unknown.

### 13. The receipt

**Picture:** A phone and the computer of the server, cut open: below the kernel, a shelf; above it the program, a desk. First the normal way: 93 small bytes go over, land on the shelf, and a small white receipt goes back: “93 received”; a card that gets no receipt is sent again. Then the program gets a pause sign. Console “test on a laptop, the phone”: sent: 93 bytes; without a receipt: 0 bytes; answer: none after 2 seconds. Console “the kernel of the server”: in the kernel of the server, not read by the program: 93 bytes. Then the program goes dark, the 93 bytes fall off the shelf, and the phone gets: Connection reset by peer. The table: 0 payments.

1. But does the network not check this? Nearly all apps use TCP, the rules for a connection.
2. For all bytes that arrive, the other computer sends a receipt. No receipt? TCP sends them again.
3. Olivia stops the program of the server, and sends a request of ninety-three bytes.
4. She gets a receipt for all. But it comes from the kernel, the core of the operating system.
5. The bytes wait there, and no program has read them. Then the program dies, and they are gone.
6. So a receipt says: it arrived at the computer. It does not say: it was read, or paid.

### 14. You hear me, I do not hear you

**Picture:** The phone and the server, two lanes between them: the upper one to the right, open; the lower one to the left. Both work first: “the connection is open”. Then a barrier comes down on the lower lane only, red. The request goes over the upper lane: 93 bytes. Console “the phone”: sent 93 bytes, without a receipt: 93; no answer after 4 seconds. In the eyes of the phone, the server gets grey. Then the picture turns to the side of the server: green, healthy; its log: paid 40, payment 8001; its answer stops at the barrier, again and again. Last, two small cards side by side: “receipt: yes, paid: no” from step 13, and “receipt: no, paid: yes”.

1. A cut can be in one direction only. Olivia opens a connection, and then she cuts the way back.
2. Now the request still comes through. But no receipt and no answer come back.
3. For the phone, this server is dead.
4. For the server, all is well. It writes into its log: paid, forty dollars.
5. Before, she had a receipt, and nothing was paid. Now she has no receipt, and it is paid.

### 15. A longer limit?

**Picture:** Console “test on a laptop, the server”. A line of time of 20 seconds with small dots: 50 payments in each second. In the middle, a grey field of 4 seconds: “the server stops”; 4 x 50 = 200 dots wait before it. Then the server goes on, and all answers come. A ruler slides over the dots: first at half a second, and 196 dots behind it get red, “came later”; then at three seconds: 61 dots are still red. Below, all 1,000 rows in the table: paid. Last, two equal grey servers side by side, one sleeps, one is broken; no sign says which is which.

1. Does a longer limit help? In a test, fifty payments come in each second.
2. In the middle, the server stops for four seconds. So two hundred payments wait.
3. Then it goes on, and it pays them all. No answer gets lost, but many are late.
4. With a limit of half a second, the phones give up on about two hundred good payments.
5. With three seconds, it is still over fifty. And the next stop can be longer than four.
6. A late server and a dead one look the same. So each limit is only a guess.

### 16. One thousand payments

**Picture:** A block of 1,000 small dots, “1 dot = 1 payment”. The calculation runs beside it, line by line. 100 dots fall out on the way there, grey: “1,000 - 100 = 900 arrive, and are paid”. Then 90 dots lose their answer, orange: “a tenth of 900 = 90”. Then the two groups stand together as one grey block “no answer: 100 + 90 = 190”, and a magnifying glass shows the inside: 100 not paid, 90 paid. Then the real line of the test, console “test on a laptop”: 177 have none, and 82 of these are paid. Last, each of the 177 sends again; 75 dots get a second dot, red: “paid two times: 75”.

1. Olivia makes her network very bad, and she counts one thousand payments.
2. Ten of one hundred requests get lost. So nine hundred arrive, and are paid.
3. Ten of one hundred answers get lost too. This is a tenth of nine hundred: ninety.
4. One hundred and ninety have no answer, and ninety of them are paid. This is nearly half.
5. The real test is close: one hundred and seventy-seven with no answer, eighty-two of them paid.
6. Now each of these phones sends again. Most arrive, and seventy-five people pay two times.

### 17. Two times, and nobody tapped

**Picture:** One phone, and one single tap. The request goes into the network box; there, a small copy machine makes two of it, and both go to the server. The log: paid 40, payment 8001; paid 40, payment 8002. Then the three who do this, each one at its word: a program in the middle with a clock, “no answer? again”; a library in the app, a small gear; a queue, a belt that brings the same card again. Last, two TCP connections, each one a pipe: inside one pipe a doubled card falls away, green; the same card through the other pipe goes in, red.

1. It can also happen with one tap. In this test, one request arrives two times.
2. Who does this? For example, a program between the phone and the server.
3. It gets no answer, so it tries again. Some libraries in an app do the same.
4. A queue is a list of work. It also gives out the same work again, when nobody says: done.
5. TCP removes such a copy, but only inside one connection. A new try opens a new one.
6. So the server must see it: this is the same payment.

### 18. A key for the payment

**Picture:** The screen of the phone of Frank: “Taxi 88, 40 dollars”, not yet tapped. A small key with a label comes out of it: 7f3a. It goes into a drawer in the phone, “saved”. Only then a finger taps. The request now has two lines: pay 40 to taxi 88; key 7f3a. It gets lost. The same request goes out again, with the same key; both keys light up blue. Then the app closes, the screen is dark, and it opens again: the drawer opens, 7f3a. The real lines, console “test on a laptop, the app”: new key, saved; (the app is closed); the key was saved before. Last, a wrong version: each tap makes its own key, 7f3a and b61c, and the server sees two payments, red.

1. So the app makes a key: a short random text, for example 7f3a.
2. When? As soon as the bill of the taxi is on the screen, and before the first tap.
3. It saves the key in the phone, and it sends it with the request.
4. For a new try of this bill, it takes the same key, also after somebody closed the app.
5. A new key for each tap does not help. The server sees two keys, and so two payments.
6. One bill, one key. Many payment services call it an idempotency key.

### 19. Key and money together

**Picture:** Console “test on a laptop, the database”. The table payments gets a new column “key”, with a small sign “each key only one time”. The command, and each part lights up at its word: INSERT INTO payments (key, ...) VALUES ('7f3a', ...) ON CONFLICT (key) DO NOTHING. First way: the key is new; one row comes, and the account goes from 200 to 160; a bracket holds both, “transaction”. Second way: the key is there; the insert makes nothing, and the old row lights up: “paid, payment 8001”. Then the test: the database goes dark in the middle of the bracket; afterwards: 0 payments, 200 dollars; then the new try: 1 payment, 160 dollars, green.

1. Now the server must remember the key. The table of the payments gets a new column for it.
2. The database has a rule for this column: each key only one time.
3. The server saves the row with its key. Is the key new? Then it also takes the money.
4. Is the key there already? Then it takes nothing, and sends the old answer again: paid.
5. Key and money are in one transaction. This means: both are saved, or none of them.
6. Without this, a crash can save the payment and lose its key. Then the next try pays again.

### 20. All six again, with the key

**Picture:** The table of step 9 again, with the same six rows. Two new columns come: “new try, no key” and “new try, with the key”. First column, row by row: 1, 2, 1, 2, 2, 2 payments; the four 2 are red. Then the other column: 1, 1, 1, 1, 1, 1, green. Row 2 opens as a small picture: the new try comes first and is paid; then the late first request comes to the table, finds 7f3a, and goes away with “paid, payment 8001”. Then two cards with the key 7f3a at the same door, 0.3 s apart: the first one is at work, the other one stands before a red light; then both get the same green card, “paid, payment 8001”. Then a card “7f3a, 45 dollars” gets a stamp: “this key belongs to a payment of 40”. Last, the block of 1,000 dots: 177 send again with their keys; “paid two times: 0”.

1. Now Olivia plays all six cases again. After each timeout, the phone sends again.
2. With no key, four of the six cases end with two payments. With the key, each one ends with one.
3. In case two, the new try is quicker than the first request, and it pays.
4. Then the late one arrives. It finds the key in the table, and takes nothing.
5. And if both come at the same moment? The database lets one wait, and both get the same answer.
6. The same key with forty-five dollars is a mistake in the app. So the server refuses it.
7. And of the one thousand payments, now none is paid two times.

### 21. What the screen says

**Picture:** The phone of Frank, large. The old screen “No network” with the button “Pay” gets a red cross and goes away. The new one: “We check your payment. Please do not pay again.”, and no button to pay. Below it a line of time with four tries: a try, 2 s; wait 1 s; a try; wait 2 s; a try; wait 4 s; a try. A counter: 4 x 2 + 1 + 2 + 4 = 15 s. Beside the line a small server with a hot head; the gaps get longer, and it cools down. Then the end of the line: “We do not know it yet. We send you a message.”, and now two buttons: “Ask again” and “Cancel, I pay cash”; from each one a line goes to the same key 7f3a. Then a hand with cash stands before a closed gate; the card “cancel 7f3a” goes to the server; the table writes 7f3a, cancelled; the answer “cancelled” comes back, and only now the gate opens, green; the late first request comes to the table, finds 7f3a, and takes nothing. Last, the same picture with the other answer: “paid”; the gate stays closed, and the hand puts the cash back.

1. The words on the screen change too. The app now says: we check your payment.
2. The button to pay goes away. Later, a new one comes: ask again.
3. The app tries four times, two seconds each. Between the tries, it waits one, two and four seconds.
4. After fifteen seconds, it says: we do not know it yet, and we send you a message.
5. The key stays in the phone. With it, the app asks again, or it cancels the payment.
6. Frank wants to pay cash? The app cancels first, and waits for the answer: cancelled.
7. If the answer is paid, he keeps his cash.

### 22. The server waits too

**Picture:** The server of Fernpay moves to the left place, where the phone stood before; on the right comes a building “another bank”. Between them the tunnel of the opening. Payment 8001 with the key 7f3a. First a row goes into the table: 8001, 7f3a, 40, “open”, blue. Only then a request with the key goes into the tunnel. The bank writes into its own list: 7f3a, 40, paid. Its answer gets lost. Console “test on a laptop, the server”: open, payment 8001, key 7f3a: now the bank; no answer of the bank: payment 8001 stays open. The two tables side by side: here “open”, at the bank “paid”. Last, the server goes dark and comes back: the row “open” is still there.

1. The money of Frank was at Fernpay. Other people pay with the card of another bank.
2. Then the server must ask this bank, over a network. Now the server stands before the tunnel.
3. So it first saves the payment, with the mark open. Only then it asks the bank, with the same key.
4. Does the bank say paid, or refused? Then the mark changes. No answer? Then it stays open.
5. Why save it first? If the server crashes in the middle, the open row is still in its table.
6. So nobody forgets this payment. Somebody must only look for it.

### 23. A job each minute

**Picture:** A clock that ticks each minute, and a small worker with a list: “open, older than one minute”. It takes row 8001 and sends the same request with the key 7f3a to the bank. Three ways, each one at its word. First: the bank finds 7f3a, “paid” comes back, and the row turns from open to paid, green. Second: row 8002, key 8c21; the bank has no such key; it pays now; green. Third: row 8003, key 91d0, a clock “10 minutes”; the worker sends “cancel 91d0”; the bank writes 91d0, cancelled; then the late first request comes out of the tunnel, finds the entry, and is refused. Fourth: row 8004, key a4f7; the bank has paid, and its answer was lost; the worker sends “cancel a4f7”, the bank answers “paid”, and the row turns from open to paid, green. The real lines, console “test on a laptop, the bank”: cancel, key 91d0: cancelled; pay, key 91d0: cancelled already.

1. A job does this. A job is a program that starts by itself, here each minute.
2. It looks for payments that are open for over a minute. It sends each one again, with its key.
3. The bank knows the key? It gives the old answer: paid. It does not know it? Then it pays now.
4. The bank gives no answer for ten minutes? Then the job stops, and cancels the key.
5. Why not only ask, and believe a no? Because the first request can still be on its way.
6. After the cancel, the bank has an entry for the key. So it refuses the late one.
7. And if the bank has paid already, it says: paid. Then the mark changes to paid.

### 24. All parts in one picture

**Picture:** One map, from left to right. The phone of Frank with the key in its drawer; the network as a tunnel; the server; below it the table with the rows key, amount, paid, open; a clock with the job; a second tunnel; the other bank with its own list of keys. Each way lights up at its word: bill and key; request with the key through the tunnel to the server; the server to the table; the answer back; then the new try on the same way; the server to the bank with the same key; the job from the table to the bank.

1. All parts in one picture. The app makes a key for the bill, and saves it.
2. The server saves key and money together, and it answers.
3. No answer? The app sends the same key again, and it gets the old answer.
4. Is the money at another bank? Then the server sends the key there, and the job asks again.
5. So each side can ask again, and the money moves one time.

### 25. The payments of the past

**Picture:** Console “a copy of the real database”. The table payments of one day, nine rows, 8001 to 8009. Then the question, and each condition lights up: the same account, the same receiver, the same amount, and less than five minutes between them. Two pairs come out: tom, kiosk 7, 4 dollars, 45 seconds; frank, taxi 88, 40 dollars, 20 seconds. Grace with taxi 12 and taxi 30 stays grey. Then two phones: Frank: “one taxi!”, Tom: “two coffees!” with two cups. Then money goes back: a row “back-8006, to frank, 40”; the account goes from 120 to 160. The command runs a second time: UPDATE 0, and the account stays at 160.

1. And the people who paid two times before? Olivia searches the old payments.
2. The same person, the same receiver, the same amount, and less than five minutes between them.
3. In the day of Frank, she finds two pairs: Frank and his taxi, and Tom at a kiosk.
4. But Tom really had two coffees. So a list is not enough, and a person must ask.
5. Frank gets his forty dollars back. This is a payment too, so it has a key of its own.
6. The key comes from payment 8006. So a second start of the program gives nothing back.

### 26. When you need no key

**Picture:** Two rows of small cards. Above, green, “again is harmless”: “show my balance”, two times 160; “my new address is 12 Main Street”, two times the same address. Below, red, “again counts two times”: “pay 40 dollars”, “send a message”, “take one from the store”. Then a bill with a printed number, 2026-118, and a database with a small sign “one payment for each bill”; the number turns into a key, green.

1. Not each request needs a key.
2. Show my balance: ask two times, and nothing changes.
3. My new address is this one: send it two times, and the address is the same.
4. You need a key when a second time counts: to pay, to order, to send.
5. Does each bill have its own number, and can it be paid only one time? Then this is your key.

### 27. Dos and don’ts

**Picture:** Two cards: Do with three rows, and Do not with three rows.

1. Do make the key before the first try, because after a timeout it is too late.
2. Do save the key and the money in one transaction, because a crash can come between them.
3. Do say: we check your payment. Because no network sounds like not paid.
4. Do not turn a timeout into failed, because the money can be gone, or go later.
5. Do not make a new key for each try, because then the server sees a new payment.
6. Do not trust the receipt of TCP, because it also comes when no program reads the bytes.

### 28. Two taps, one payment

**Picture:** The hall of step 1 again, Frank with his suitcase. His screen: “Taxi 88, 40 dollars”, a tap, the wheel; the sign of the mobile network changes to the wifi. Then: “We check your payment. Please do not pay again.”, with no button to pay. After the wheel, the button “Ask again” comes. He taps it. “Paid”, green. Then the console “the real server, log”: paid 40, payment 9120, key c05e; key c05e is there already: payment 9120, paid. The list of the day: one payment, 40. Behind the scene again: the tunnel, the car with its number plate c05e, and at the far end the list with the same number and a tick. Your turn: an editor with one line, “key = ?”.

1. Some weeks later, Frank stands in the same hall, and his taxi waits. He taps, and the wheel turns.
2. The phone changes to the wifi again. Now the app says: we check your payment.
3. Frank taps: ask again. Then he sees: paid.
4. In the log are two lines again. But the later one says: this key is there already. One payment.
5. Now it is your turn. Look for a request in your app that moves money. Where is its key made?
6. If it has none, or a new one for each try, you have the fault of this video.
