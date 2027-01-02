# When help keeps it down: storyboard

**Claim:** A small fault becomes a long failure when all phones ask again at the same time. So limit the retries for all of them together, and throw away requests that nobody waits for.

**The idea:** One of two servers stops for thirty seconds on a Friday evening, and for two hours no phone shows the word paid. A radio quiz with one phone line shows one time, in steps 3 and 4, how redial keeps a line busy when the prize is gone. Then the film builds the evening slowly: a promise, a fault and a failure, a spare server and what both servers need, a phone that stops waiting, and one retry that helps. With eight hundred payments in a second, three retries each make 3,200 requests against 1,000 that the servers can do. Max plays it on his laptop: the fault ends, and the storm stays, because the servers answer people who left. He tries a pause, a budget and a look at the time of each request. At the end, the same fault costs some guests an answer, for thirty seconds.

| Real thing | In the story |
|---|---|
| The two servers | The one phone line of the radio station |
| The phones of the guests | The listeners |
| A retry | The redial key |
| The fault at nine o’clock | The prize: it only starts it |

## Where the comparison stops

1. A busy phone line says no at once. A server takes the request, and works on it later, also for a phone that stopped waiting. This is the difference that makes the storm so strong.
2. Max, Fernpay, the evening and all its numbers are an example: 800 payments in a second, 500 for one server, a timeout of 2 seconds, three retries, a queue for 50,000. The simulation uses exactly these numbers. It has no random part, except in the pause, so each run prints the same.
3. In real life, the numbers go up and down in each second. Then a queue starts earlier, also below 1,000.
4. The front program is called a load balancer or a gateway in real life. Another video builds one. Fernpay has two of them, because one alone is a single point of failure. Each one has a jar of its own: 400 payments pay for 40 retries, two times 40 is 80.
5. In step 1, “no phone shows the word paid” is true for the steady storm. In the simulation, good answers stop about six seconds after the start of the fault. And after the new start at 21:20, 2,909 good answers come in three seconds. So “zero” is true for the rest of the two hours. The run of two hours in step 13 has no new start.
6. In step 2, 800 payments in a second are a large app. The servers are green because the check asks only if they work, and not if the answers help somebody.
7. In step 7, “one day in a hundred” is for the head, and real servers are better. Measured in a simulation of one million days: both down on 94 days, so about 1 in 10,000. On average, this is right; in 10,000 real days it can also be zero or three.
8. In step 8, the exact number is ten days of the drive and one more day of both servers. Measured: 1,075 days in one million.
9. In step 8, “update one server first” is what the colleague did. It was right, and the evening shows that it is not enough.
10. In step 9, two seconds are a choice. Take a timeout from the response times of your own server, and not from a feeling.
11. In step 10, the retry waits in the phone only. If the phone is switched off, nobody asks again, and the payment stays open. The video “Did he pay or not?” shows what to do then.
12. In step 10, both servers use one list of paid numbers, in a place that needs a spare too. They save the number together with the money.
13. In step 11, the wait of 2.4 seconds is for the end of the fourth second. The first phones give up at about second 15.
14. In step 12, a retry costs the server as much work as a new payment, also if the payment is already made. In real life, the look into the list can be cheaper. If it is nearly free, this storm ends by itself. Measured: at a tenth of a payment, the storm stays for two hours. At a twentieth, all is good from second 163, and with a free look from second 77.
15. In step 13, the demo plays 200 seconds. The test with two hours is another demo of the lab. Both are simulations on one laptop, and not the real app.
16. In step 14, a request that finds the queue full gets lost. Its phone waits two seconds for nothing. In ten simulated minutes, 427,243 of 480,000 payments were made when nobody waited any more.
17. In step 16, a new start of the servers does not empty a queue that stands before them. So Max does this too.
18. In step 16, with exactly 250 payments nothing gets better. In the simulation, 240 in a second end the storm after about 20 minutes, and 260 never end it. In the night, fewer guests come, so many storms end by themselves then.
19. In step 16, each payment that is not let in is a guest with a clear message. This is better than a wheel of eight seconds, and much better than money that goes too late.
20. In step 17, the pause is one, two and four seconds, and the random part makes it up to half shorter. If always the same few phones ask, a longer pause also makes fewer requests in a second. Here, new phones come all the time, so it does not.
21. In step 17, the cut of one second is measured: with retries at once, 776 payments were not paid. With pauses, all were. Each request gets a “no” at once there. If a request only gets lost, the phone waits two seconds, and then the cut is over also with no pause.
22. In step 18, the jar holds ten coins at most. So after a quiet hour, not thousands of retries can come together.
23. In step 18, an old version of the app is not a danger, if its requests say that they are a retry. An app that says “new” each time can trick the jar. Then the front program must know the number of the payment.
24. In step 19, the budget alone does not help in the fault: no answer is good from about second 16 until second 117. The queue need not be empty for this: below 2,000 waiting requests, the wait is under two seconds. (11,000 - 2,000) / 120 = 75 seconds after the fault. No retry at all would be quicker, second 77. But then each lost request is an error for a guest.
25. In step 20, a server can begin at 1.9 seconds, and the phone stops at 2. So in real life, a few payments are still made with no good answer. In the simulation it is none, because an answer needs no time on its way there. A real limit is a little shorter than the timeout, because the answer needs time on its way.
26. In step 20, 300 of 800 payments in each second get no good answer in the fault. Only a third server helps them.
27. In step 21, half of a payment is an example. If a look costs a tenth, the storm ends at once also with no budget.
28. In step 23, a third server makes 1,500, and 1,000 if one stops. In the simulation, no answer is late then. But a slow bank or a slow disk can hit all three, so the limit for retries is needed too.
29. In step 27, 15,000 of 24,000 payments of the thirty seconds get a good answer in the simulation.
30. All tests ran on one Mac (Apple M2 Max, macOS 27.0.1, JDK 25), 1 January 2027.

## Steps

| Step | Title | View | About |
|---|---|---|---|
| 1 | Thirty seconds, two hours |  | 31 s |
| 2 | Both servers are green |  | 33 s |
| 3 | One phone line |  | 35 s |
| 4 | Where Fernpay is different |  | 32 s |
| 5 | The promise |  | 30 s |
| 6 | One part breaks |  | 34 s |
| 7 | Two in place of one |  | 30 s |
| 8 | The drive that both need |  | 34 s |
| 9 | How long do you wait? |  | 28 s |
| 10 | Ask one more time |  | 36 s |
| 11 | The queue grows |  | 31 s |
| 12 | Four times eight hundred |  | 35 s |
| 13 | The fault ends, the failure stays |  | 34 s |
| 14 | Answers for nobody |  | 34 s |
| 15 | A circle that needs no fault |  | 30 s |
| 16 | How the evening ended |  | 37 s |
| 17 | A pause before each retry |  | 41 s |
| 18 | Who can count? |  | 36 s |
| 19 | Eighty, and not 2,400 |  | 33 s |
| 20 | Throw the old ones away |  | 36 s |
| 21 | Is one cure enough? |  | 30 s |
| 22 | One map |  | 31 s |
| 23 | Who stopped the server? |  | 33 s |
| 24 | A repair with a name |  | 29 s |
| 25 | When no retry is right |  | 27 s |
| 26 | Dos and don’ts |  | 32 s |
| 27 | Another Friday, and your turn |  | 35 s |

Total: about 14:44.

### 1. Thirty seconds, two hours

**Picture:** Max at his desk at night, an open laptop, and beside it the large monitor with one graph: “phones that see paid”. The line stands at 800, falls to 0 at 21:00 and stays there, with one tiny peak at 21:20. A clock in the corner goes from 21:00 to 23:00 at the third sentence. At the fourth, two small servers on the monitor, both green. Behind the scene: a revolving door, seen from the front. A crowd pushes from outside, and the wings are blocked. The hall inside is empty. The crowd is red, and a counter above the door says “3,200 come, 0 get an answer”. At the last sentence, a rope with a gate stands before the door and lets people through in small groups; the door turns, and the counter is green: “880 come, 800 get an answer”. Expected: “30 seconds of trouble”. Wrong: “Two hours with no answer”.

1. It is Friday, nine in the evening. Max looks after Fernpay, an app to pay with the phone.
2. One of its servers stops. Thirty seconds later, it works again.
3. But two hours later, still no phone shows the word paid.
4. No part is broken any more, so Max finds nothing to repair.
5. The cause looks like help: each phone that gets no answer asks again.
6. This video shows how such help can stop a full app, and how to limit it.

### 2. Both servers are green

**Picture:** The name card of Max, “developer at Fernpay, on call”. A small clock: 21:00. Two servers as racks, “server 1” and “server 2”; at the second sentence, a parcel “new version” goes into server 2, it is dark for 30 seconds, and then it gets green again. Under both a bar “busy: 100%”. Then the graph, large: “phones that see paid, in one second”: 800, then 0 from 21:00 on. Then a table in a restaurant: a guest with a phone, the wheel, a small counter 1 to 8 seconds, and then “No answer”. Last, the two green servers again, and a question mark over the arrow that leaves them.

1. Max is a developer. Tonight he is on call: if something breaks, his phone rings.
2. At nine, a colleague starts a new version on server two. This takes thirty seconds.
3. Since then, both servers are green again, and both are busy, one hundred percent.
4. But before, eight hundred phones in each second saw the word paid. Now it is zero.
5. In a restaurant, a guest presses pay. The wheel turns for eight seconds, and then: no answer.
6. Two servers work as much as they can. But for whom?

### 3. One phone line

**Picture:** Soft 3D. In the middle a small radio station with one telephone on a desk, one line, and a prize, a bicycle. Around it many small houses with a listener and a phone. At “at the same moment”, a wave of thin lines goes from all houses to the one telephone. One line gets green, all others hear “busy”. Close: a thumb on the key “redial”. Then all thumbs at the same time. Then the bicycle leaves the station, its place is empty; the lines still come, as many as before. Last, a woman at a road with two cars that touched each other, a phone at her ear: “busy”, red.

1. Think of a radio station with one phone line. The first caller wins a bicycle.
2. A thousand listeners call at the same moment. One gets through. All others hear the busy sign.
3. What do you do? You press redial, at once. For you alone, this is right.
4. But a thousand people do the same, again and again.
5. The bicycle goes after one minute. The radio does not say it, so all still press redial.
6. Now a woman wants to report an accident on the road. The line is busy, and she cannot get through.

### 4. Where Fernpay is different

**Picture:** The two worlds side by side. Left the station with its one telephone, right the two servers of Fernpay. Lines at their words: telephone = servers, listeners = phones of the guests, redial = asking again. Over the left a small sign “busy: no”, and the caller is gone at once, nothing stays. On the right, each request lies down in a long row before the servers, and stays there. At the last sentence, one phone at the left end gets grey and goes away, and its request still lies in the row. Then all goes away, and an empty stage stays.

1. The bicycle only started it. Redial keeps the line busy. At Fernpay, it is the same.
2. The servers are the phone line. The guests are the listeners, and their phones press redial.
3. One thing is different. A busy line says no at once, and then it has no more work with you.
4. Fernpay takes each request, and lets it wait in a row. So it works on it later.
5. It does this even if the guest went home. To see why this hurts, we build the evening slowly.

### 5. The promise

**Picture:** The stage of the film, and it stays until the end. From the left to the right: a group of phones; the front program, a small gate; the queue, a row of places; server 1 above server 2. Under it an empty graph, “good answers in one second”. Each part comes at its word. One blue request goes the full way, and a green answer “paid” comes back to its phone; a small clock at the phone shows less than 2 s. Then the numbers: on each server “500 in a second”, a bracket “1,000”. At the phones “800 in a second”. The graph gets its first line: 800, green. The queue is empty.

1. Fernpay gives a promise: you press pay, and you see paid within two seconds.
2. The phone sends a request. First, it comes to a small program that stands before the servers.
3. This front program puts it into a queue, a row of requests. The next free server takes it.
4. One server can do five hundred payments in a second. Two servers together can do one thousand.
5. On a Friday evening, eight hundred payments come in each second. So nobody waits for long.

### 6. One part breaks

**Picture:** The same stage. Server 2 gets dark, a sign “stopped”. Then two cases, one after the other, with a calendar page each. “Monday, 10:00”: 400 in a second, server 1 does all 400 of its 500; the graph: 400 in, 400 good, a green tick at the promise; the word “fault” at the dark server, blue. Then “Friday, 21:00”: 800 in a second, server 1 does 500, and a small red heap of requests grows before it; the promise “paid within 2 s” gets a crack, red; the word “failure” over the full stage. Last, two lines: “a part: fault”, “the promise: failure”.

1. Now server two stops. Is this bad? It depends on the hour.
2. On a Monday morning, four hundred payments come in each second. Server one does them alone.
3. One part is broken, and each guest still sees paid. A broken part is called a fault.
4. On Friday evening, eight hundred come in, and server one can do only five hundred.
5. Guests must wait too long, so the app breaks its promise. This is called a failure.
6. Parts will always break. Our work is that a fault does not become a failure.

### 7. Two in place of one

**Picture:** Two servers, each one over its own calendar: a block of 10,000 small squares, one square is a day. In the block of server 1, 100 squares get red: “1 in 100”. These 100 squares come out as a block of 10 by 10. Then the days of server 2 go over the same 100: one single square gets dark red: both down. The calculation, one line at a time: 10,000 / 100 = 100; 100 / 100 = 1. Last, the scales: server 1 alone with “500” and the crowd of Friday with “800”, a red mark at “alone”.

1. Why does Fernpay have two servers? A spare part for the same work is called redundancy.
2. Say that one server is down on one day in a hundred: one hundred days in ten thousand.
3. The other one is the same. So on one of these hundred days, it is down too.
4. With one server, we have a hundred bad days. With two, only one.
5. But this is true only if one server alone can do all the work. On Friday, it cannot.

### 8. The drive that both need

**Picture:** The same two servers. Under them a drive with a small lock sign “password of the bank”, and a line from each server to it. The block of 10,000 days: ten squares get red, “drive: 1 in 1,000”. At “both servers stop”, the drive gets dark, and both servers get dark with it. Beside it the console “a small simulation on a laptop”, one million days: server 1 is down: 10,107 days; both are down: 94 days; both are down, or the drive: 1,075 days (`demos.log`, TwoServersDemo). Then the name “single point of failure” at the drive, blue. At “bug”, the same small bug sign in both servers. Last, a parcel “new version” goes only to one server, and the other one keeps the old version.

1. And it is true only if the two stop for different reasons.
2. Both servers read the password of the bank from the same drive. They cannot work without it.
3. The drive is better than a server: it is down on one day in a thousand.
4. But this is ten days in ten thousand, and each time, both servers stop.
5. A part that alone can stop everything is called a single point of failure.
6. A bug is such a part too, if both servers run the same version. So update one server first.

### 9. How long do you wait?

**Picture:** Close: one phone, the way to the front program, and the request that falls down in the mobile network before it arrives. The phone: the wheel turns, a clock runs 1 s, 5 s, 60 s, grey. A question mark: “lost, or only slow?”. Then the clock goes back to 0, and a red line stands at 2 s: “timeout”. At 2 s, the wheel stops. Last, another request that lies in the queue, number 900 in the row; its phone stops at 2 s and gets grey, and the request stays in the row, still blue.

1. Now look at one phone. Its request gets lost in the mobile network. What does the phone see?
2. Nothing. And it looks the same as an answer that is only slow.
3. Without a limit, the phone waits for ever. So at Fernpay, a phone waits for two seconds.
4. Such a limit for a wait is called a timeout.
5. But nobody tells the server that the phone gave up. The request stays in the queue.

### 10. Ask one more time

**Picture:** The same phone. Request one: lost, 2 s. Then the same request leaves again, with the word “retry”; it goes the full way, and “paid” comes back, green. Beside it what the guest saw: the wheel for a little more than two seconds, and “paid”. Then the other case: the request arrives, the server takes the money, and the answer “paid” falls down on its way back. At “number”, each request gets a plate “payment 7001”, and the retry has the same plate. Between server 1 and server 2 stands one small list, with a line to each: “7001 paid”, written by server 1. The retry comes to server 2, its finger finds 7001, and only the answer goes back; the money stays as it is. Last, a small film card: “Did he pay or not?”.

1. What can the phone do now? It sends the same request again. This is called a retry.
2. This time, the answer comes: paid. For one lost request, a retry is a good cure.
3. But maybe the first request arrived, and only its answer got lost. Does the guest pay two times?
4. No, because each payment has a number of its own, and the retry has the same number.
5. Both servers write each paid number into one list. If it comes again, they only repeat: paid.
6. A later video builds this. Its title is: Did he pay or not?

### 11. The queue grows

**Picture:** The full stage again, Friday evening. A clock of its own in seconds, from 0. Second 10: server 2 gets dark. Arrows: 800 in, 500 out, and the calculation 800 - 500 = 300. The queue fills: second 10: 300; 11: 600; 12: 900; 13: 1,200 (real lines: `demos.log`, second 10 and 13). Then a new request stands at the end of the 1,200, and the calculation 1,200 / 500 = 2.4 seconds. Beside it the phone with its red line at 2 s. At “too late”, the answer arrives at a grey phone. At the last sentence, a retry leaves this phone.

1. Back to Friday evening. Our clock starts at zero. At second ten, server two stops.
2. In each second, eight hundred requests come and five hundred go. So three hundred more must wait.
3. After four seconds, twelve hundred wait in the queue.
4. Server one does five hundred in a second. So a new request now waits two point four seconds.
5. But its phone waits only two. So the answer comes too late.
6. And the phone does what it always does. It sends a retry.

### 12. Four times eight hundred

**Picture:** One phone with its line of time: 0 s request, 2 s retry, 4 s retry, 6 s retry, 8 s gives up. Then the stage of one single second, a tall frame. Four groups of phones come into it, each one a block of 800 (one dot is ten phones), one below the other at its words: “new: 800”, “from 2 seconds ago: 800”, “from 4 seconds ago: 800”, “from 6 seconds ago: 800”. The counter: 800, 1,600, 2,400, 3,200. Last, the two servers with their bracket “1,000”, and 3,200 stands before it, red.

1. A phone at Fernpay sends up to three retries, one each two seconds. Then it gives up.
2. Now look at one single second. Eight hundred new payments come in.
3. The phones from two seconds ago got no good answer. So they send eight hundred retries.
4. The phones from four seconds ago do the same, and those from six seconds ago too.
5. Four times eight hundred: this makes three thousand two hundred requests in one second.
6. A retry costs as much work as a new request here. And both servers can do only one thousand.

### 13. The fault ends, the failure stays

**Picture:** The console of Max, “a simulation on his laptop”. The command of RetryStormDemo with retry is there. The table comes line by line, with the real numbers (`demos.log`, RetryStormDemo retry, shortened: say so in the title): second 9: 800 requests, 800 good; 20: 3,200, 0 good; 40: 3,200, 0; 41: 3,200, 0; 100: 3,200, 0; 199: 3,200, 0. Above the table a small line of time: the fault from 10 to 40, red, and server 2 green again from 40 on. Beside it the graph of good answers: 800, then down to 0, and a long flat line. At the question, a hand stops the table at second 40. Last, the line from NightDemo, part 1: second 7199: 3,200, 0.

1. Max plays the evening again on his laptop, with a small program that counts requests.
2. At second nine, all is well: eight hundred good answers. Good means that the phone still waits.
3. At second twenty, three thousand two hundred requests come in, and no answer is good.
4. At second forty, server two works again. So when do good answers come back?
5. Second forty-one: zero. Second one hundred: zero. And at the end, after two hundred seconds: zero.
6. Then he lets the program play two full hours. It ends with zero too.

### 14. Answers for nobody

**Picture:** The stage at second 100. The queue is full: “50,000”, and new requests fall down at its end. Both servers are green and take the oldest ones. The calculation: 50,000 / 1,000 = 50 seconds. One request is followed in blue: its phone beside it with a clock: at 2 s it gets grey; the request goes on, 10, 30, 50 seconds; the server works on it; the answer flies to a dark phone, red. Then two bars for one second of both servers: “work: 1,000”, “goodput: 0”. Last, the guest of the restaurant puts cash on the table, and 50 seconds later a line “paid 23 dollars, payment 7001” comes on the server.

1. Why? The queue has room for fifty thousand requests. It is full, and the rest get lost.
2. The servers take the oldest first, one thousand in a second. So each one waits fifty seconds.
3. But its phone waited for two seconds. Nobody is there when the answer comes.
4. So both servers work all the time, and nobody gets a good answer.
5. The number of good answers in a second is called goodput. Here it is zero.
6. And it gets worse: the server still takes the money, and the guest already paid in cash.

### 15. A circle that needs no fault

**Picture:** A circle of three cards, one comes at each word: “full queue” -> “late answers” -> “retries” -> “full queue”. The red arrow “fault” comes from outside and starts the turn. Then this arrow goes away, and the circle still turns. Inside the circle the name “retry storm”, blue, and under it, small, “metastable failure”. Then a ball in a hollow on a hill: a push brings it into the second hollow, the hand goes away, and the ball stays there. Last, 800 new guests, each one with four small cards, come into the circle from the left, again and again, under a clock that goes from 21:00 on.

1. Look at the circle: a full queue makes late answers, they make retries, and these fill the queue.
2. The fault started the circle. Now the circle does not need it any more.
3. This is called a retry storm. In books, you also find the name metastable failure.
4. It means: a push brings the system into a bad state, and it stays there when the push is over.
5. Why does nobody get tired? Each second brings eight hundred new guests, with four requests each.

### 16. How the evening ended

**Picture:** A clock: 21:20. The stage: a hand empties the queue, both servers get dark, and both come back. The console “a simulation on his laptop”, RetryStormDemo restart (`demos.log`, shortened): second 130: 1,000 good; 131: 1,000; 132: 909; 133: 0; 199: 0. The graph: a short green hill of three seconds, and then 0. Then the calculation: 1,000 / 4 = 250. The clock: 23:00. At the front program a small switch “let in: 1 of 4”; three of four phones see “Please try again in some minutes”, and no retry leaves them. 200 x 4 = 800, under the 1,000. The queue gets shorter: 50,000 / 200 = 250 seconds. Then the switch goes back to “all”, and the graph stands at 800, green (RetryStormDemo quarter).

1. At twenty past nine, Max empties the queue, and starts both servers again.
2. For three seconds, good answers come. Then it is zero again, because the phones never stopped.
3. Each payment brings four requests. So the servers win only below two hundred and fifty payments.
4. At eleven, Max does this sum. He lets only one of four new payments in, two hundred in a second.
5. The others get a clear no, and send no retry. So eight hundred requests come, and one thousand go.
6. After about four minutes, the queue is empty. Then he lets all payments in, and the app works.

### 17. A pause before each retry

**Picture:** A new sheet: “the next Friday”. One phone with its line of time, now with pauses: wait 1 s, 2 s, 4 s, each pause two times as long. Then ten phones one below the other: first all marks stand in one column; at “random”, the marks move a little to the left and right. The console “a simulation on his laptop”, RetryStormDemo pause (`demos.log`, shortened): second 100: 3,194 requests, 0 good; 199: 3,225, 0. Beside it the four cards of one payment: the gaps between them get wider, and there are still four. Last, a small line of time with a cut of one second, and each request in it gets a “no” at once: with no pause, four marks inside the cut, red; with pauses, a mark after the cut, green.

1. The storm is over. But the next fault will come, so what must Max change?
2. First idea: make a pause before each retry. One second, then two, then four.
3. Each pause is two times as long, and this is called exponential backoff.
4. Each phone also adds a random part, called jitter. So they do not all come at the same moment.
5. Max tries it. Three thousand two hundred requests come again, and no good answer.
6. Why? A pause moves a retry, but it does not remove it. Each payment still makes four requests.
7. A pause helps if the line is cut for one second, and each request gets a no at once.

### 18. Who can count?

**Picture:** Four phones, each one in its own closed room with one small card “my payment”; none sees the others. Then the walls go away, the ways of all phones come together at the front program, and it gets an eye. On each request a mark: “new” or “retry”. Then, on the front program, a glass jar. Ten new payments go by one after the other, and each one drops a tenth of a coin; after the tenth, one full coin lies in the jar. A retry comes, the coin goes out, and it may go into the queue. The next retry comes, the jar is empty: a small gate closes, “no”, and the phone stops at once.

1. So we need fewer retries. But which phone must stop?
2. A phone sees only its own payment. It cannot know that thousands of others ask again too.
3. One place sees them all: the front program. And each request says if it is new or a retry.
4. So the front program gets a jar. Each new payment puts a tenth of a coin into it.
5. Each retry costs one coin. So after ten new payments, one retry may go into the queue.
6. If the jar is empty, the front program says no at once, and the phone gives up.

### 19. Eighty, and not 2,400

**Picture:** The jar with the name “retry budget: 10%”. The calculation, one line at a time: 800 / 10 = 80; 800 + 80 = 880; the bar of both servers, 1,000, with 880 in it and a free place “120”. Then the console “a simulation on his laptop”, RetryStormDemo budget, typed; the table (`demos.log`, shortened): second 20: 880 requests, 0 good; 39: 10,982 wait; 60: 880, 0 good, 8,462 wait; 100: 0 good, 3,662 wait; 120: 1,000 good; 199: 800 good. The last line: good again from second 117. Beside it the graph: 0 until 117, then 800. The queue gets slowly shorter, its old requests in grey.

1. This is called a retry budget. Here it is ten percent.
2. Eight hundred payments put eighty coins into the jar. So at most eighty retries go in.
3. This makes eight hundred and eighty requests. The servers can do one thousand, so now they win.
4. Max tries it. But at second sixty, still no answer is good. Why?
5. After the fault, eleven thousand wait. Each second takes only one hundred and twenty away.
6. More than a minute later, the answers are good again. So the budget ends the storm, but slowly.

### 20. Throw the old ones away

**Picture:** The queue from near: old requests, grey, and behind them new ones, blue. At “time”, the front program stamps each new request: “21:00:12”. A server takes a request, looks at the stamp and at its clock: “7 seconds old”, and drops it into a basket; the money is not moved. The next one: “1 second old”, it works, and “paid” goes to a phone that still waits. Then the console “a simulation on his laptop”, RetryStormDemo both (`demos.log`, shortened): second 20: 880 requests, 500 good; 39: 500 good; 40: 1,000 good; 60: 800 good. Graph: 800, 500 from second 10 to 40, 1,000 for some seconds (the queue gets empty), then 800.

1. What are these eleven thousand? Most are requests of phones that gave up long ago.
2. So the front program writes the time on each request when it comes in.
3. Before a server begins to work, it looks at this time. Is the request older than two seconds?
4. Then it throws it away. It takes no money, and the next request gets its place.
5. Max tries it, together with the budget. In the fault, five hundred answers in a second are good.
6. This is all that one server can do. And from second forty on, all is good again.

### 21. Is one cure enough?

**Picture:** A table with four rows, and it fills row by row: “pause: never”, “budget: second 117”, “throw away: second 40”, “both: second 40” (`demos.log`). Then the small look of a server at an old request, under a lens: a tiny piece of work, “a look”. The calculation: 3,200 looks x 1/2 = 1,600; the bar of both servers, 1,000, is full and red. Console line from NightDemo, part 6: “skip costs 0.5 of a payment, 3 retries: never in 600 seconds”. Then the budget before it: only 880 come, and the line “skip costs 0.5 of a payment, budget: good again from second 40”, green. Last, the two cures hand in hand: the jar and the basket.

1. Max also tries each cure alone. To throw old requests away is enough in this test.
2. So why does he keep the budget? In the test, a look at an old request costs nothing.
3. In real life, the server must first receive it and read it. Say that this costs half of a payment.
4. Then three thousand two hundred looks are the work of sixteen hundred payments. The storm stays.
5. With the budget, only a few old ones come. So he takes both.

### 22. One map

**Picture:** The map, drawn from the left to the right on the known stage. Phone: a clock “timeout 2 s”, a plate “number 7001”. Front program: the jar “1 retry for 10 payments”, the stamp “time”. Queue. Two servers, each one with three small signs in this order: the clock (too old?), the list (already paid?), the money. Under it one graph with two lines: “requests” and “good answers”. At the last but one sentence, the storm as a picture in this graph: requests go up to 3,200, good answers go down to 0. Last, the same evening with both cures: requests 880, good answers 500 for thirty seconds, then 800.

1. Look at the full way of a payment. The phone has a timeout, and a number for each payment.
2. The front program writes the time on the request, and it lets one retry in for ten new payments.
3. Then the request waits in the queue. The server looks: is it too old? Is this number already paid?
4. Only then it takes the money, and sends the answer.
5. One graph shows both the requests and the good answers. Many requests and no good answer: a storm.

### 23. Who stopped the server?

**Picture:** A meeting room on Monday. Five people at a table, a board “Friday, 21:00”. A question on the board: “Who?”. A finger points at one colleague, who gets small; a red cross comes on the finger. Then a door with the next faults: a broken disk, a pulled plug, each one leads to the same picture of the storm. Then the word “Who?” goes away, and “Why was it possible?” comes, green. Three lines under it, each at its sentence: “Why was one server too few? 500 < 800”, “Why did it grow? No limit for retries”, “Why two hours? No graph of the requests”.

1. On Monday, the team looks back. Somebody asks: who stopped the server?
2. A colleague did, for the new version. But if we stop here, nothing gets better.
3. Next time, a disk breaks, and the same storm comes. So Max asks: why was it possible?
4. Why was one server too few? Because on Friday, it can do five hundred, and eight hundred come.
5. Why did it grow? Because the retries had no limit.
6. And why did it take two hours? Because no graph showed how many requests came in.

### 24. A repair with a name

**Picture:** The same board. Each of the three answers gets a card beside it: “a third server”, “retry budget, and throw old requests away”, “graph: requests beside good answers”. On the card in the middle a name and a date are written by hand: “Max, until Friday”. Under it, grey and crossed out, the card “be more careful”. Then the name “blameless review”, blue, over the board. Last, a list of payments “made too late”, and money goes back from Fernpay to the guests, one after the other.

1. Each answer becomes a repair, with a name and a date. The budget: Max, until Friday.
2. “Be more careful” is no repair, because tomorrow another person sits there.
3. This is called a blameless review. It looks for the gap in the system, not for a guilty person.
4. So nobody must hide what happened, and the team learns all of it.
5. And the guests who paid in cash? The team finds each late payment, and gives the money back.

### 25. When no retry is right

**Picture:** Three cards, one at each case. Card 1: the answer “no: not enough money”, and the same request again with the same “no”. Card 2: a request with no plate, two times, and “40 dollars, 40 dollars”, red. Card 3: a phone with one retry, behind it a program with three retries; the arrows get more and more. Then a small script on one computer and one server: three arrows with pauses, green, “no jar needed”.

1. When is a retry wrong? If the answer is a clear no, for example: not enough money. It stays no.
2. If a request has no number of its own. Then the guest can pay two times.
3. And if the program behind you already sends retries. Then yours multiply them.
4. On the other side, one small script with one server needs no budget.
5. Two or three retries with a pause are enough there.

### 26. Dos and don’ts

**Picture:** The board with the dos on the left and the don’ts on the right, each line at its sentence with a small picture of the film. Do: a timeout (the clock with the red line). Do: count retries where all requests meet (the jar). Do: throw old requests away (the basket). Don’t: retries with no limit (the circle). Don’t: a test with one phone (one phone and a tick, behind it the crowd). Don’t: ask who (the finger).

1. Do give each wait a timeout, because no answer looks the same as a slow one.
2. Do count the retries where all requests come together, because no phone sees the others.
3. Do throw old requests away, because they take the time of the new ones.
4. Do not send retries with no limit, because they keep the queue full after the fault.
5. Do not trust a test with one phone. The storm comes only with many.
6. And do not ask who did it. Ask why it was possible.

### 27. Another Friday, and your turn

**Picture:** The desk of the opening, two Fridays later, 21:00. On the board of step 24, small, the card “a third server” still has its date “next month”. On the monitor the graph with its two lines. The program on server 1 stops, the server gets dark, and 30 seconds later it is green. Good answers: 800, then 500 for thirty seconds, then 1,000 for some seconds (the queue gets empty), then 800; requests: 800, 880, 800. A small yellow mark over the thirty seconds: “some guests: no answer”. Max looks at it, and closes his laptop. The restaurant: the guest presses pay, “paid”, green. Then a card “Your turn” with two empty fields: “requests for one payment: ...”, “calls in a second: ...”, a multiplication sign between them, and a line “more than the server can do?”.

1. Two Fridays later, there are still only two servers. Server one stops for thirty seconds.
2. In this time, some guests get no answer. The graph goes down to five hundred.
3. Then it is at eight hundred again. Max looks at it, and closes his laptop.
4. Now it is your turn. Search for the word retry in your own code.
5. For each place, write down how many requests it makes of one, and how many calls come in a second.
6. Multiply the two. If this is more than your server can do, give the retries a budget.
