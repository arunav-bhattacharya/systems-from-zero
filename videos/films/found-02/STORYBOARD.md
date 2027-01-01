# Latency: storyboard

**Claim:** An average can be small while some people wait very long. Look at p50 and p99, add counts and not percentiles, and send a load test by the clock.

**The idea:** Sarah waits eight seconds for a payment in the app, and the dashboard says 0.2 seconds on average. The pizza shop shows one time, in steps 3 and 4, that an average can be the time of nobody. Then Helen splits the wait into work and queue, sees how the wait explodes at a busy worker, sorts one hundred payments to p50 and p99, adds the counts of servers, and finds the lie in a speed test that stops together with the server.

| Real thing | In the story |
|---|---|
| The payments | The deliveries |
| The average | 30 minutes on average |
| The middle payment, p50 | A family in the middle, 20 minutes |
| The slow payment, p99 | The family with the cold pizza |

## Where the comparison stops

1. A pizza shop has ten deliveries, and a payment service has thousands each minute. For a p99 you need thousands of values and not ten.
2. The list of 98 and 2 payments is an example, made by brief/runs/found-02/day.sh. The commands and their outputs are real.
3. The worker, the ten servers, the speed test and the page with 100 services are simulations of the course (labs/sim). Their outputs are real runs, and each run prints the same numbers.
4. The dashboard, the names and the shop are examples.

## Steps

| Step | Title | View | About |
|---|---|---|---|
| 1 | The average hides the slow ones |  | 40 s |
| 2 | A green screen |  | 37 s |
| 3 | Ten pizzas |  | 28 s |
| 4 | The family in the middle |  | 20 s |
| 5 | A question and an answer |  | 23 s |
| 6 | Work and wait |  | 27 s |
| 7 | One worker, three payments |  | 35 s |
| 8 | How busy is the worker? |  | 27 s |
| 9 | The wait explodes |  | 30 s |
| 10 | Why does it explode? |  | 31 s |
| 11 | One hundred payments |  | 25 s |
| 12 | p50 and p99 |  | 29 s |
| 13 | Ten servers, ten numbers |  | 39 s |
| 14 | Count into boxes |  | 38 s |
| 15 | The test says: all is well |  | 37 s |
| 16 | The test stops too |  | 43 s |
| 17 | Send by the clock |  | 28 s |
| 18 | One page, one hundred answers |  | 34 s |
| 19 | Ask a second server |  | 35 s |
| 20 | The full way |  | 23 s |
| 21 | When is the average enough? |  | 27 s |
| 22 | Dos and don'ts |  | 34 s |
| 23 | Sarah again, and your turn |  | 34 s |

Total: about 12:04.

### 1. The average hides the slow ones

**Picture:** Sarah in a supermarket with a basket and her phone. The app Fernpay: $23.00, a wheel that turns, eight seconds. Behind the scene: a hill with a long flat foot to the right. 98 small figures stand under the top, and far to the right two stand alone, in red, under the mark 8 s. A flag on the crowd says average. At the title the flag moves to the far right and says p99, green.

1. Sarah is in a supermarket. She pays in the app, and she wants to leave.
2. The wheel turns for eight seconds, and the people behind her look at her.
3. In the office, the screen of the team is green: two tenths of a second, on average.
4. Both numbers are true. So nobody gets an alarm, and nobody repairs the app.
5. The cause is the average: ninety-eight quick payments hide the two slow ones.
6. The topic is latency: how long people wait, and how to see the slowest one in a hundred.
7. In this video, you split a wait, you read p ninety-nine, and you check a speed test.

### 2. A green screen

**Picture:** Helen, a round portrait. A message of the support: a customer waited eight seconds. The dashboard of the payment service with one line: average 209 ms, green. Then the terminal: grep pay-042 payments.log, and the line with ms=8000.

1. Helen is a developer at Fernpay, and her team builds this app.
2. A message comes in from the shop: a customer had to wait eight seconds.
3. Helen opens the dashboard, a page with numbers about the work of the app.
4. It shows one number, the average time of a payment, and it is green.
5. Then she searches the log, the file in which the app writes a line for each payment.
6. And there it is: eight thousand milliseconds. A millisecond is a thousandth of a second.
7. So the green number is not wrong. But it does not show Sarah.

### 3. Ten pizzas

**Picture:** A pizza shop in soft 3D, an oven and a counter. Ten houses in a row, each one with its minutes: nine times 20, one time 120. The sum comes below: 180 + 120 = 300, divided by 10 = 30. No house has 30.

1. Think of a pizza shop. One evening, it makes ten deliveries.
2. Nine families wait twenty minutes each.
3. The last family waits two hours, and the pizza is cold.
4. The shop adds all the minutes and divides by ten. The average is thirty minutes.
5. But no family waited thirty minutes. The average is the time of nobody.
6. Is the shop too slow? The average says no, but the last family says yes.

### 4. The family in the middle

**Picture:** The same ten houses, sorted from the shortest wait to the longest. The house in the middle gets a blue mark, 20 minutes. The last one gets a red mark, 2 hours.

1. Now put the ten families in a row, from the shortest wait to the longest.
2. A family in the middle waited twenty minutes. This is the normal evening.
3. The last one waited two hours. This is the bad evening.
4. These two numbers tell the truth. The payments need the same two.

### 5. A question and an answer

**Picture:** The phone of Sarah at the left, a server at the right. An arrow: request, pay $23.00. An arrow back: response, paid. Above both a bar with the time between them: response time.

1. Back to the payment. What happens when Sarah presses pay?
2. Her phone sends a question over the network: please take twenty-three dollars.
3. This question is called a request. The computer that answers it is the server.
4. Its answer, the word paid, is called a response.
5. The time between the two is the response time. This is what Sarah feels.

### 6. Work and wait

**Picture:** One long bar of 8,000 ms. A very thin green part: work, 50 ms. The rest clay: wait, 7,950 ms. Below it the line of the log: work=50 wait=7950 ms=8000. Two cards: only the work: 50 ms; work and wait: 8,000 ms.

1. Where do eight seconds go? The log shows two parts of this time: the work and the wait.
2. The work for this payment took fifty milliseconds. A blink of an eye takes longer.
3. All the other time, the payment waited, and nobody worked on it.
4. Eight thousand less fifty: so the wait was seven thousand nine hundred and fifty milliseconds.
5. If you measure only the work, you see fifty. Sarah sees eight thousand.

### 7. One worker, three payments

**Picture:** A worker as a machine with one place. Three payments come at the same moment: A, B, C. A line of time with three bars: A 0 to 10, B waits 10 and works 10, C waits 20 and works 10. Then the payment of Sarah behind a long grey block: a report.

1. Why does a payment wait? Because a worker does one thing at a time.
2. A worker is the part of a program that does the work for a request.
3. Take a small example: here, each payment needs ten milliseconds of work.
4. Three payments come at the same moment.
5. The first is ready after ten milliseconds, the second after twenty, the third after thirty.
6. The row of things that wait for a worker is called a queue.
7. Sarah stood in such a queue: a long report for the shop was in front of her payment.

### 8. How busy is the worker?

**Picture:** One second as a bar with 100 places of 10 ms. 50 places fill: busy, 50%. Then 90 places: 90%. A number shows the free places: 50, then 10.

1. How long is the queue? This depends on how busy the worker is.
2. Fifty payments come each second, and on average, each one needs ten milliseconds of work.
3. Fifty times ten: this is five hundred milliseconds of work in one second.
4. So the worker is busy half of the time, fifty percent. This is called utilization.
5. With ninety payments, it is ninety percent. It sounds good: the worker is almost never free.

### 9. The wait explodes

**Picture:** The terminal with the real output of QueueDemo. Beside it three bars on one scale: 50% 20 ms, 90% 99 ms, 99% 903 ms. In each bar the same small green part: 10 ms of work.

1. Helen tries it with a small program: one worker, and a million payments at random times.
2. The work is random too. On average, it is ten milliseconds for a payment.
3. At fifty percent, a payment takes twenty milliseconds on average: ten of work, ten in the queue.
4. At ninety percent, it takes ninety-nine.
5. At ninety-nine percent, it takes nine hundred and three milliseconds.
6. The work did not change: ten milliseconds on average. All the rest is the queue.

### 10. Why does it explode?

**Picture:** Two rows of one second. Row 1, 50%: many free places between the payments, and a small queue is gone at once. Row 2, 99%: one single free place, and the queue grows.

1. Look at the free time of the worker.
2. At fifty percent, half of each second is free. A short queue is gone at once.
3. At ninety-nine percent, only ten milliseconds of each second are free.
4. Payments come at random, so sometimes three come together, and a queue starts.
5. With so little free time, the queue stays, and the next payments come behind it.
6. So a worker needs free time. If you plan for one hundred percent, you plan for a queue.

### 11. One hundred payments

**Picture:** 100 small squares in a block: 98 blue, 2 clay. The terminal: the awk command and 209. The sum beside it: 98 x 50 = 4,900, 2 x 8,000 = 16,000, together 20,900, divided by 100 = 209. No square has 209.

1. Now the number for the dashboard. Helen takes one hundred payments out of the log.
2. Ninety-eight took fifty milliseconds, and two took eight thousand.
3. She adds them and divides by one hundred. The average is two hundred and nine.
4. This is the green number, two tenths of a second. But no payment took this time.
5. It is the time of nobody, as in the pizza shop.

### 12. p50 and p99

**Picture:** The 100 payments as thin bars, sorted from the quickest to the slowest. A mark at number 50: p50, 50 ms. A mark at number 99: p99, 8,000 ms. The terminal: sort -n times.txt | sed -n '50p;99p', output 50 and 8000.

1. So she does the same as with the families. She sorts the payments, the quickest first.
2. Number fifty is in the middle: fifty milliseconds.
3. This is called p fifty. Half of the payments took this time or less.
4. Number ninety-nine took eight thousand milliseconds. This is p ninety-nine.
5. Ninety-nine of a hundred took this time or less. So it shows how bad a slow payment is.
6. Such numbers are called percentiles. And p ninety-nine shows Sarah.

### 13. Ten servers, ten numbers

**Picture:** Ten servers as racks, each one with its p99: nine times 25 ms, one time 900 ms, clay. Below it the terminal with the last lines of PercentileDemo: average of the ten p99s 113 ms, p99 of all 100,000 requests 900 ms.

1. A large app has many servers. Can one take the average of their p ninety-nines?
2. Helen tries it with ten servers. Nine of them say twenty-five, and one says nine hundred.
3. The average of the ten numbers is one hundred and thirteen milliseconds.
4. But for all requests together, the real p ninety-nine is nine hundred. Why?
5. On the slow server, fifteen of a hundred requests are slow. This is one point five percent of all.
6. So the slowest one percent, and also p ninety-nine, are slow requests of this server.
7. So never take the average of p ninety-nines. Again, it is the time of nobody.

### 14. Count into boxes

**Picture:** Two servers, each one with three boxes: up to 100 ms, up to 1 s, more than 1 s. Server A: 98, 0, 2. Server B: 97, 0, 3. A third row comes below: 195, 0, 5. Payment number 198 falls into the last box, clay.

1. What can one add? Counts. So each server counts its payments into boxes.
2. One box is for the quick ones, up to one hundred milliseconds. The last box is for the slow ones.
3. Server A counts ninety-eight quick ones and two slow ones. Server B: ninety-seven and three.
4. Add the boxes: one hundred and ninety-five quick ones, and five slow ones.
5. Ninety-nine percent of two hundred is one hundred and ninety-eight.
6. So look for payment number one hundred and ninety-eight. It is in the slow box.
7. Counts in boxes are called a histogram. Add them, and you see in which box p ninety-nine is.

### 15. The test says: all is well

**Picture:** The terminal with LyingLoadTestDemo, the line closed, timed from send: p99 9.02 ms. A green card: p99 9 ms. Then the last column gets a ring: max 1.40 s.

1. Helen repairs the cause: the long reports get a worker of their own.
2. Before the release, she wants to know how quick the app is. So she runs a speed test.
3. A test program plays the customers. It sends requests, and it writes down each time.
4. This is called a load test. Hers asks for the balance of an account, a very small request.
5. It sends one thousand of them each second, for thirty seconds.
6. The result looks good: p ninety-nine is nine milliseconds.
7. But one number does not fit. The slowest request took one point four seconds.

### 16. The test stops too

**Picture:** A line of time. The server has a pause of 1.4 s, a clay block. Above it the ten connections of the test: each one sends one request and then waits, empty. Below it the customers: 1,400 small marks that go on and on in the pause.

1. What happened there? For one point four seconds, the server stopped. This can happen.
2. The test has ten connections to the server. Each one sends a request and waits for its answer.
3. So in the pause, each connection waits with one request. This gives only ten slow times.
4. Ten of thirty thousand is far less than one percent. So p ninety-nine does not show them.
5. But a new customer does not wait for the answer of another one.
6. In this time, fourteen hundred of them open the app.
7. The test sends these requests only after the pause. So it does not see their wait.
8. This fault is called coordinated omission: the test leaves out the bad moment.

### 17. Send by the clock

**Picture:** The same line of time. Now the test sends one request at each tick of a clock, also in the pause. The terminal: open, fixed arrival rate, p99 1.28 s. Two cards: 9 ms clay, 1.28 s green.

1. The cure: do not wait for the answer. Send by the clock, one request each millisecond.
2. And measure from the planned time, because a customer does not start later.
3. Helen tests the same server with the same pause.
4. Now p ninety-nine is one point two eight seconds, and not nine milliseconds.
5. The server did not change. Only the test tells the truth now.
6. So she finds the pause before the customers find it.

### 18. One page, one hundred answers

**Picture:** The phone with the start page of the app at the left. 100 small services as a block of 10 by 10 tiles. 99 get green at once, one stays clay, and the page waits. The sum: 0.99 x 0.99 ... = 0.37. Then 100 pages: 63 clay.

1. One more trap. The start page of the app asks one hundred small services.
2. Each service is quick in ninety-nine of one hundred cases. This sounds good.
3. But the page is ready only when the last answer is there.
4. So all one hundred must be quick. If they are slow at different moments, you can calculate it:
5. Ninety-nine percent, multiplied one hundred times, is only thirty-seven percent.
6. Sixty-three of one hundred pages wait for a slow answer.
7. A rare thing becomes the normal thing, because one page asks so many times.

### 19. Ask a second server

**Picture:** The page asks server 1. After 15 ms with no answer, a second arrow goes to server 2, which has the same data. The answer of server 2 comes first. The table of FanOutDemo: p99 1000 ms, with the second request 30 ms, 1.0% more requests.

1. What helps? Often, two servers have the same data.
2. The page waits fifteen milliseconds. If no answer comes, it asks the second server too.
3. Then it takes the first answer that comes.
4. In Helen's test, p ninety-nine of the page goes from one second to thirty milliseconds.
5. It costs only one percent more requests. This is called a hedged request.
6. It helps only if the second server is not slow for the same reason.
7. Use it only to read. A payment can run two times, and then the customer pays two times.

### 20. The full way

**Picture:** One map of all parts: the phone, the request, the queue, the worker, the response, the boxes of the histogram, p50 and p99.

1. Look at the full way of a payment, with all the words.
2. The request leaves the phone, and waits in the queue.
3. The worker does its work, and the response goes back.
4. The full time goes into a box of the histogram.
5. From the boxes, Helen sees p fifty for the normal payment, and p ninety-nine for the slow one.

### 21. When is the average enough?

**Picture:** A table with three rows: a person waits: p50 and p99. A sum, such as the cost of a month: the average. Ten requests a day: look at each one.

1. You meet these numbers in each graph of a service, in each alarm, and in each speed test.
2. If a person waits, take p fifty and p ninety-nine.
3. If you need a sum, for example the cost of a month, the average is right.
4. And with ten requests a day, you need no percentile. Look at each one.
5. Our one hundred payments were a small example. For a real p ninety-nine, take thousands.

### 22. Dos and don'ts

**Picture:** The board with the dos and the don'ts. Do: p50 and p99. Do: free time for the worker. Do: send by the clock. Don't: average of percentiles. Don't: trust a p99 alone, look at the slowest. Don't: ask two times for a payment.

1. Do show p fifty and p ninety-nine, because the average hides the slow ones.
2. Do give the worker some free time, because the wait explodes when it has none.
3. Do send a load test by the clock, because a new customer does not wait for an old answer.
4. Do not take the average of percentiles. Add the counts of the boxes.
5. Do not trust a test that shows only p ninety-nine. Look at the slowest request too.
6. And do not ask two servers for one payment, because the customer can pay two times.

### 23. Sarah again, and your turn

**Picture:** The dashboard with p50 and p99 and an alarm line at 1 s. One morning p99 is red, Helen moves the report, p99 is green again. Sarah pays, paid at once. At the end a card: Your turn: put the p99 beside the average.

1. Helen puts p ninety-nine on the dashboard, with an alarm at one second.
2. One morning it turns red, before the shop is full.
3. A new report runs on the worker of the payments, and the payments wait behind it.
4. She moves it to the other worker, and the number is green again.
5. Sarah presses pay, and she can leave at once.
6. Now it is your turn. Open one graph of your own service.
7. Does it show the average? Then put p ninety-nine beside it, and look for your Sarah.
