# Load balancers and time limits: storyboard

**Claim:** Each wait needs its own limit, and a connection that was quiet for long can be dead. So the side that sends the next request must close it first.

**The idea:** Each morning the first ticket fails, and nobody sees why. The taxi office shows one time, in steps 3 and 4, a limit, a second try, an order number, and one number for many servers. Then the film builds the load balancer, kills a server, follows a connection through a quiet night, makes the night seven seconds long, and sets the clocks in the right order.

| Real thing | In the story |
|---|---|
| The limit for a wait | You wait one minute for an answer |
| A second try | You call again after a pause |
| A number for each purchase | The order number |
| The load balancer | The taxi office |

## Where the comparison stops

1. You hear when a telephone line is dead. A program sees it only when it sends something.
2. The network of the film is a small copy in Docker (labs/env/net/morning.sh). Its balancer forgets after 5 seconds, as an example for 350. The outputs are real runs.
3. 350 seconds is the default for TCP of a Network Load Balancer of AWS, which sends a reset at the next packet. Other computers on the way can send nothing, and then the request waits until its limit.
4. The limit for the answer ends at the start of the answer in the HTTP client of Java up to version 25. Other clients can count in another way.
5. Some L4 balancers keep the address of the caller. The one of the film does not.
6. The log of 30 days, the hours of the night, the p99 of 400 ms and the server with 400 seconds are examples.
7. The pool of the film holds one connection. A larger pool can have more than one dead connection in the morning.

## Steps

| Step | Title | View | About |
|---|---|---|---|
| 1 | The first call after a quiet night |  | 38 s |
| 2 | Thirty mornings |  | 28 s |
| 3 | A taxi at night |  | 29 s |
| 4 | One number for all taxis |  | 23 s |
| 5 | One address, two servers |  | 28 s |
| 6 | Emma sees it work |  | 20 s |
| 7 | One server dies |  | 31 s |
| 8 | Two kinds of balancers |  | 32 s |
| 9 | Who is the caller? |  | 26 s |
| 10 | The open connection |  | 22 s |
| 11 | The quiet night |  | 33 s |
| 12 | Half past five |  | 25 s |
| 13 | A night of seven seconds |  | 31 s |
| 14 | Try again. Is it safe? |  | 26 s |
| 15 | A number for each purchase |  | 30 s |
| 16 | The pool is first |  | 34 s |
| 17 | Three waits in one call |  | 30 s |
| 18 | Ten seconds, and no limit |  | 39 s |
| 19 | Twenty-seven requests for one click |  | 32 s |
| 20 | All clocks on one line |  | 29 s |
| 21 | When you do not need this |  | 22 s |
| 22 | Dos and don'ts |  | 32 s |
| 23 | The next morning, and your turn |  | 26 s |

Total: about 11:05.

### 1. The first call after a quiet night

**Picture:** Emma at her desk beside a round window. The app Cityline: first ticket of the day, an error, and after a second press it works. Behind the scene: a desk telephone with a small green lamp at the left, its cable goes through a wall, and behind the wall the cable is cut, in red. At the title the cable is whole and green, and a tag at the phone says: new after 5 minutes.

1. Emma is at her desk. Each morning, the first ticket of the day fails.
2. The customer presses the button again, and it works. In the next morning, it fails again.
3. Emma tries it all day, and she cannot see the fault. All lamps in the office are green.
4. The program keeps a connection open, so that the next ticket is quick.
5. But in the night, a computer between the two sides cuts it, and it tells nobody.
6. The topic is load balancers and time limits.
7. In this video, you put one address before two servers, and you give each wait its own limit.

### 2. Thirty mornings

**Picture:** Emma, a round portrait. The log of 30 days: three of its lines, each at about half past five, each with Connection reset. A small line of one day: night quiet, one red mark at 05:30, then traffic all day. The sum: 30 errors in 30 days.

1. Emma is a developer at Cityline. She looks at the log of the last thirty days.
2. It has thirty errors, one for each morning. Each one is at about half past five.
3. And each one has the same text: connection reset. So the other side threw the connection away.
4. In the day, a ticket goes out each second, and nothing fails.
5. So the fault needs a quiet time. No test of the team waits so long.

### 3. A taxi at night

**Picture:** You at the left with a telephone, a taxi office at the right. A clock: one minute with no answer, then you stop. A short pause, then a second call. Beside it, grey: one hour.

1. It is late, and you want a taxi. You call the taxi office, and you say your address.
2. You wait for the answer for one minute, and not for one hour. So your wait has a limit.
3. No answer comes, so you make a short pause, and you call again.
4. But did the office hear the first order? If it did, two taxis come.
5. So you say your order number each time. Now the office sends only one taxi.

### 4. One number for all taxis

**Picture:** The office in the middle, three taxis at the right: one is free, one is busy, one has a broken engine. Your call goes only to the office. The office sends the free one.

1. You do not know the phone numbers of the drivers. You know only the number of the office.
2. The office knows which taxis are free, and which one is broken.
3. So it gives you a good one, and you do not see the change.
4. Cityline has the same form: one app, one office in the middle, and two ticket servers.

### 5. One address, two servers

**Picture:** Left the app, right two servers: ticket-a and ticket-b. First: only ticket-a, and it stops, clay: no tickets. Then both, and a computer in the middle with one address 10.10.1.2. Requests 1, 2, 3, 4 go left and right in turns.

1. With one server, each stop of this server is a stop for all customers.
2. So Cityline has two: ticket-a and ticket-b. But the app knows only one address.
3. A computer in the middle has this address. It gives each new connection to one of the two.
4. The first one goes to ticket-a, the second one to ticket-b, and then it starts again.
5. This computer is called a load balancer, because it shares the load.

### 6. Emma sees it work

**Picture:** The terminal: four curl commands to 10.10.1.2. The answers: ticket-a, ticket-b, ticket-a, ticket-b. Beside each answer a small sign of its server.

1. Emma starts a small copy of this on her computer, and she sends four requests.
2. They all go to the same address. The first word of each answer names the server.
3. Ticket-a, ticket-b, ticket-a, ticket-b. The balancer takes turns.
4. The app does not know that two servers work for it.

### 7. One server dies

**Picture:** ticket-b is off. The balancer does not know: request 2 and 4 get Empty reply, clay. Then a clock: each 5 seconds the balancer asks both servers: are you well? No answer, 1 of 2. No answer, 2 of 2, out of the list. After this, four answers from ticket-a.

1. Now Emma stops ticket-b. The balancer does not know it yet.
2. So each second request goes to a dead server, and it gets an empty reply.
3. But the balancer asks each server every five seconds: are you well?
4. The first time, ticket-b gives no answer. The second time, it is out of the list.
5. Two times, because one lost answer does not prove that a server is dead.
6. This question is called a health check. After it, all four requests work.

### 8. Two kinds of balancers

**Picture:** Two lanes. Above, L4: one long connection from the app, and the requests 1 to 4 all go to ticket-a. Below, L7: the same connection, and each request goes to another server. Under each the real output of four lines.

1. Until now, each request had its own connection. Now the ticket program sends four on one.
2. All four go to ticket-a. Why does ticket-b get nothing?
3. This balancer chooses a server when a connection opens. After that, it only passes the bytes on.
4. It is called a layer four balancer. It shares connections, and not requests.
5. A layer seven balancer reads each request, and it chooses each time: a, b, a, b.
6. So with few long connections, layer four can give one server too much work.

### 9. Who is the caller?

**Picture:** One ticket on its way: connection 1 from the app to the balancer, connection 2 from the balancer to the server. The log of ticket-a: from 10.10.2.2 in each line. The real address of the app: 10.10.1.10. Then a header: X-Forwarded-For: 10.10.1.10, in green.

1. So one ticket needs two connections: app to balancer, and balancer to server.
2. So here, the log of ticket-a shows the same caller in each line: the balancer.
3. The real address of the app is not there.
4. A layer seven balancer can help. It writes the address into a header of the request.
5. The header is called X-Forwarded-For. A caller can write it too, so trust only your own balancer.

### 10. The open connection

**Picture:** The ticket program with a small box: the pool. In it, one connection with a green lamp. Ticket 1 takes it and gives it back, ticket 2 takes it. No new hello. A bar: with a new connection long, with the pool short.

1. Now back to the night. The ticket program does not open a connection for each ticket.
2. It keeps one in a box, and each ticket takes it, uses it, and gives it back.
3. You know this box: the connection pool. It saves the hello at the start.
4. The pool believes that a connection in the box is good.

### 11. The quiet night

**Picture:** A line of time from 01:00 to 05:30. At 01:00 the last ticket. At 01:05:50 the balancer throws the connection away: 350 seconds. Then a long grey night, 16,200 seconds. The pool still has its green lamp.

1. At one in the night, the last ticket is sold. Then nobody buys for four and a half hours.
2. These are sixteen thousand two hundred seconds with no traffic.
3. But a balancer must remember each connection, and this costs memory.
4. So it has a rule: a connection that is quiet for three hundred and fifty seconds, it forgets.
5. This time is called the idle timeout. Six minutes later, the connection is dead.
6. The balancer does not tell the app. So in the pool, the lamp is still green.

### 12. Half past five

**Picture:** 05:30. The first ticket takes the connection from the pool, with its green lamp. It goes to the balancer, the balancer does not know this connection, and it sends a reset, clay. ticket-a and ticket-b see nothing. Then the second try: a new connection, and it works.

1. At half past five, the first customer comes. The pool gives out its connection.
2. The balancer gets a packet for a connection that it does not know.
3. So it answers with a reset: throw this connection away. And the ticket fails.
4. No server saw the request, so their logs are clean.
5. The customer presses again. Now the pool opens a new connection, and the ticket works.

### 13. A night of seven seconds

**Picture:** The terminal: the balancer with an idle timeout of 5 s. The program sends at 0, 2 and 9 seconds. Three lines: 200, 200, failed with Connection reset. Under it the log of the balancer: idle for 5 s, forgotten. Data after the idle timeout, sending a reset.

1. Emma cannot wait for a full night at each test. So she makes the night short.
2. In her copy, the balancer forgets after five seconds.
3. The program sends a ticket at zero, at two, and at nine seconds.
4. The first two work. The third one comes after seven quiet seconds: connection reset.
5. The log of the balancer shows both moments: it forgets, and then it sends the reset.
6. Now the fault comes at each try, so she can test a cure.

### 14. Try again. Is it safe?

**Picture:** Two cards. Left, green: set the seat to 14, two times: seat 14. Right, clay: sell one ticket, two times: two tickets, 9.60 in place of 4.80. Between them the question: did the first one arrive?

1. The first idea: if a ticket fails, the program sends it again.
2. But after an error, the program does not know how far the first request came.
3. “Set the seat to fourteen.” Do this two times, and the seat is fourteen. This is safe.
4. “Sell one ticket.” Do this two times, and the customer pays for two.
5. A request that you can safely send two times is called idempotent.

### 15. A number for each purchase

**Picture:** The request with a number: purchase 7001. ticket-a writes it in a list that both servers use, and sells ticket 4711. The answer is lost, clay. The same request again with the same number. The server finds 7001 in its list and gives the same ticket 4711, green. Paid one time.

1. As with the taxi, a number helps. The app gives each purchase its own number.
2. Both servers use one list. A server writes the number into it, and it sells the ticket.
3. Then the answer gets lost. So the app sends the same request with the same number.
4. The next server finds the number in this list. So it sells nothing, and gives the same ticket.
5. Now a second try is safe. But the best error is the one that does not come.

### 16. The pool is first

**Picture:** Two clocks: the pool 30 s, the balancer 5 s: clay, the balancer is first. Then the pool 4 s, the balancer 5 s: green, the pool is first. The terminal: three times 200. Then the real numbers: pool 300 s, balancer 350 s.

1. The second idea is the real cure. The pool has a clock of its own.
2. In the test, it kept a quiet connection for thirty seconds, and the balancer only for five.
3. So the balancer was first, and the pool did not know.
4. Emma sets the pool to four seconds. After this, the pool never uses the connection again.
5. The third ticket opens a new one. Three times two hundred, which means OK, and no reset.
6. At Cityline, the balancer waits three hundred and fifty seconds. So the pool gets three hundred.

### 17. Three waits in one call

**Picture:** One call as a line of time with three parts: connect, wait for the answer, read the answer. Above each part its own clock: connect 0.3 s, answer 1 s. The p99 of the server: 400 ms, a mark below the 1 second.

1. Emma now looks at all limits of the program. One call waits for more than one thing.
2. First it waits for the connection. This is only a few trips, so a short limit is enough.
3. Then it waits for the answer. Of one hundred answers, ninety-nine come in under half a second.
4. So a limit of one second is enough here. A longer wait has little hope.
5. Without a limit, a program can wait for minutes, and the customer is gone.

### 18. Ten seconds, and no limit

**Picture:** The terminal with the four lines of Timeouts.java. Line 3 in clay: 10.0 s, 200, 20 bytes. Under it twenty small pieces on a line, one each half second. Line 4 in green: a limit for the full call, 2.0 s.

1. She tests the limits with a bad server. In this test, each one is one second.
2. An address with no computer: the call stops after one second. Good.
3. A server that thinks for three seconds: the call stops after one second. Good.
4. But the third call needs ten seconds, and no limit stops it. Why?
5. The answer starts at once. Then it comes in twenty small pieces, one each half second.
6. In her client, this limit ends when the answer starts. So nobody looks at the rest.
7. A limit for the full call stops it after two seconds. Such a limit is called a deadline.

### 19. Twenty-seven requests for one click

**Picture:** Three programs in a row: shop, ticket program, seat program. Each one tries three times. One click becomes 3, then 9, then 27 arrows. The last program lies under them, clay. Then only the last caller tries again, 3 arrows, green.

1. One more thing about a second try. At Cityline, three programs call each other in a row.
2. The last server is ill. Each of the three programs tries three times.
3. So one click becomes three requests, then nine, and then twenty-seven.
4. A server that is ill gets twenty-seven times the work. So it cannot get well.
5. Only one program may try again: the one directly before the fault.
6. And it makes a short pause first, with a random length, so that not all come at once.

### 20. All clocks on one line

**Picture:** One line with six clocks from the shortest to the longest: connect 0.3 s, answer 1 s, full call 2.1 s, then a gap, pool 300 s, balancer 350 s, server 400 s. Under the first three: one call. Under the last three: a quiet connection. The sum: 1 + 0.1 + 1 = 2.1.

1. Now put all clocks on one line, from the shortest to the longest.
2. For one call: first the connection, then one answer, and then the full call.
3. The full call has two tries: one second, a short pause, one more second. So two point one.
4. For a quiet connection: first the pool, then the balancer, and the server at the end.
5. The side that sends the next request must be first. Then nobody sends into a dead line.

### 21. When you do not need this

**Picture:** A table with three rows: two servers or more: a balancer. One server, and a short stop is allowed: no balancer. Few requests in an hour: no pool, a new connection for each request, slower and with no dead connection.

1. You meet these clocks in each service that calls another one.
2. With two servers or more, you need a balancer with a health check.
3. With one server, and if a short stop is allowed, you do not need one.
4. And with few requests in an hour, you do not need a pool. Then no quiet connection can die.

### 22. Dos and don'ts

**Picture:** The board with the dos and the don'ts. Do: a limit for the full call. Do: the pool closes first. Do: a number for each purchase. Don't: a second try in each program. Don't: trust the header of a caller. Don't: test only with traffic.

1. Do set a limit for the full call, because small pieces can pass all other limits.
2. Do let the pool be first, because the balancer does not tell you.
3. Do give each purchase a number, because then a second try is safe.
4. Do not try again in each program, because three times three times three is twenty-seven.
5. Do not trust a header from outside, because each caller can write it.
6. And do not test only with traffic, because this fault needs a quiet time.

### 23. The next morning, and your turn

**Picture:** Emma beside the round window, morning light. 05:31, the first ticket: 200, green. The log of the month: 0 errors. Then the card: Your turn: write down three idle times: pool, balancer, server.

1. The next morning, Emma opens the log. The first ticket of the day works.
2. After five minutes, the pool did not use the old connection again. So the ticket got a new one.
3. Now it is your turn. Look for three numbers in your system.
4. How long does your pool keep a quiet connection, how long the balancer, and how long the server?
5. Is the pool the smallest one?
