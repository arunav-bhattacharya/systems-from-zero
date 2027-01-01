"""The seven parts of lesson found-02: one part for each chapter of the film (videos/films/found-02), with Helen, the payment of Sarah and the same
numbers. The film tells the story, the stage is the map, and these texts are the work at the desk."""

P0 = """Two numbers describe the same app. The dashboard says 209 ms, and Sarah waited 8 seconds. Both come from this log:

```text payments.log
pay-041 work=50 wait=0 ms=50
pay-042 work=50 wait=7950 ms=8000
pay-043 work=50 wait=0 ms=50
```

Each line is one payment. `ms` is the full time in milliseconds, and a millisecond is a thousandth of a second. Of the 100 payments in the log, 98 took 50 ms and two took 8,000 ms.

The dashboard adds all the times and divides by 100:

```text
(98 x 50 + 2 x 8,000) / 100 = 20,900 / 100 = 209 ms
```

No payment took 209 ms. So the average is a correct sum, but it describes nobody. It also cannot tell you how many people waited, or how long. This is the danger for a team: the number looks good, no alarm comes, and the slow payments stay.

The box makes this log on your computer. It is an example, so that you can check each sum in your head. The later parts use simulations of the course with up to 1,000,000 requests. In a simulation, the clock and the random numbers belong to the program, so you get the same output as this page.

Next action: make the log, and find the payment of Sarah."""

P1 = """Split each response time into the work and the wait. Most of a long response time is wait.

| Word | Meaning | Sarah's payment |
|---|---|---|
| Response time | From the send of the request to the answer | 8,000 ms |
| Service time | Something works on the request | 50 ms |
| Wait | Nothing works on it | 7,950 ms |

The wait has more than one place. A request waits in a queue for a worker, for a connection to a database, or for the disk. It also travels over the network.

Be careful with the word latency. Many people use it for the full response time, and some use it only for the wait. So ask what a dashboard measures, and where:

- A measurement inside the worker sees only the work.
- A measurement at the door of the server also sees the queue.
- Only the phone sees the network too.

A worker does one request at a time. In most programs it is a thread, a line of work inside the program. With 10 ms of work for each request, three requests at the same moment are ready after 10, 20 and 30 ms. The mean is 20 ms, and the work is the same for each.

Next action: split the payment of Sarah with the box."""

P2 = """The wait grows slowly at first, and then it explodes. Keep some free time for each worker.

Utilization is the share of time that a worker is busy. Multiply the requests of one second by the service time:

```text
50 requests x 10 ms = 500 ms of work in 1,000 ms = 50%
```

For one worker, with requests and work at random, the theory of queues gives the mean response time:

```text
mean response time = service time / (1 - utilization)

50%   10 / 0.50 =    20 ms
90%   10 / 0.10 =   100 ms
99%   10 / 0.01 = 1,000 ms
```

The box simulates this worker with 1,000,000 requests in each row. Our run gave 20, 99 and 903 ms. At 99%, even 1,000,000 requests are too few for a stable mean. With other random numbers, this row can be far above or far below 1,000 ms. The work in this run is random, with a mean of 10 ms. If each request needs exactly 10 ms, the mean at 90% is 54 ms: a shorter queue, and the same steep curve.

A second rule is Little's law, for a system that keeps up with its work. The mean number of requests inside is the number that comes each second, times the mean time inside.

With 2,000 payments a second and 50 ms each, 100 payments are inside at each moment. So they need at least 100 connections to the database. With only 20, the program can do 20 / 0.05 = 400 payments a second, and the queue grows each second. The last two columns of the output check this law.

Next action: run the box, and guess the mean at 95% before you read it."""

P3 = """Show p50 and p99, and not the average. Sort the values and count:

| Number | Place in 100 sorted values | Here | Question |
|---|---|---|---|
| Average | nowhere | 209 ms | What does it cost in sum? |
| p50, the median | number 50 | 50 ms | How is a normal payment? |
| p99 | number 99 | 8,000 ms | How bad is a slow payment? |

A percentile is the time that a given share of requests stayed within. So 99% of the requests took the p99 or less, and about 1% took longer. People call the slow end of the sorted values the tail.

Choose the percentile for the number of values that you have. With 100 values, one single slow payment more or less moves the p99. Take it from thousands of values.

Is one slow request in 100 important? One customer sends many requests, so many customers meet a slow one. Amazon writes in its Dynamo paper (2007) that it states its targets at the p99.9. An average does not protect the customers with the most data. This fact is from the paper, and we did not measure it.

Next action: calculate the three numbers with the box."""

P4 = """Never take the average of percentiles. Add the counts of the servers, and then read the percentile.

Ten servers share 100,000 requests. Nine of them have a p99 of 25 ms. On the tenth one, 15% of the requests take 900 ms. Our run gave:

| Question | Answer |
|---|---|
| The average of the ten p99 values | 113 ms |
| The p99 of all 100,000 requests | 900 ms |

The slow requests are 1.5% of all. The p99 leaves out only the slowest 1%, so it lands in the slow part. The average of the ten numbers belongs to no request.

Counts add up. So each server counts its requests in boxes, one box for each range of times. This is a histogram:

| Box | Server A | Server B | Sum |
|---|---|---|---|
| up to 100 ms | 98 | 97 | 195 |
| up to 1,000 ms | 0 | 0 | 0 |
| more | 2 | 3 | 5 |

Of 200 payments, the p99 is number 198. The first box ends at number 195, so number 198 is in the last box. A histogram gives you a range and not an exact value. Narrow boxes give a narrow range. The lab builds boxes that grow by 2%, and each answer is within 1% of a real value.

Next action: run the box, and write your guess for the p99 of all requests."""

P5 = """Send a load test by the clock, and measure from the planned time. A test that waits for each answer hides a pause of the server.

The box tests a simulated server with small requests of about 0.5 ms, 1,000 each second. After 10 seconds, the server stops for 1.4 seconds. A real server can do this, for example when it cleans its memory (garbage collection). Three tests look at the same pause:

| Test | p99 | Slowest |
|---|---|---|
| Waits for the answer, time from the send | 9.02 ms | 1.40 s |
| Waits for the answer, time from the plan | 1.28 s | 1.40 s |
| Sends by the clock | 1.28 s | 1.40 s |

The first test has 10 connections. In the pause, each one waits with one request. So the test writes ten slow times, but at this rate 1,400 customers come in the pause. The requests that it planned for the pause go out later, and their clock starts later too. This is coordinated omission: the test and the server leave out the bad moment together.

Two cures work:

1. Send by the clock, whatever the server does. Books call this an open model.
2. Keep the old test, and measure each request from its planned time.

The tool wrk2 was made for this. Its README shows the same on a real web server with a pause of 1.4 seconds. The p99 was 1.27 s with the cure, and 6.04 ms without it. These two numbers are from the README.

A quick check for each report: read the slowest request beside the p99. If it is a hundred times larger, ask how the test sends.

Next action: run the box, and find the column in which the first test shows the pause."""

P6 = """One page that waits for many answers is as slow as the slowest one. So a rare slow answer becomes the normal case.

Each service is quick 99 times in 100. A page that needs all of them is quick only if each one is quick. Here N is the number of services, and they are slow at different moments:

```text
chance that all are quick = 0.99^N

  1 service     0.99     1% of the pages are slow
 10 services    0.904   10%
100 services    0.366   63%
```

Our run gave 1.1%, 9.5% and 63.2%. One page that asks many services is a fan-out, and this effect has the name tail latency amplification.

A hedged request cuts the wait for the unlucky one. The page waits 15 ms. If no answer came, it asks a second server with the same data, and it takes the first answer. Our run gave a p99 of 30 ms in place of 1,000 ms, with 1.0% more requests. Two conditions are necessary:

1. The servers are slow for different reasons. If the same bad release is on both, the second answer is slow too. The last row of the output shows this.
2. The request can run two times with no damage. A read can. A payment cannot, if the bank does not recognize the second one.

These rules come from the faults of this lesson:

| Do | Because |
|---|---|
| Show p50 and p99 | The average hides the slow ones |
| Leave the worker some free time | At 99%, 10 ms of work took 903 ms |
| Add counts of servers | The average of p99 values belongs to nobody |
| Send a load test by the clock | A new customer does not wait for an old answer |

Next action: run the box, and then open one graph of your own service."""

ANALOGY = ("In the pizza shop, a delivery is a payment, and the minutes at the door are the response time. Nine families wait 20 minutes, and one waits two hours. "
           "The average is 30 minutes, and no family waited so long. The picture stops here: ten deliveries are enough to see one bad evening, but a p99 needs thousands of values.")


def sections(figs, tries, refs):
    return [
        {"h": "Two numbers, both true", "q": "How can a dashboard be green while Sarah waits eight seconds?", "next": "Where do the eight seconds go?",
         "steps": [1, 4], "body": P0, "no_figure": "The log has three columns of numbers. The film shows the dashboard and the pizza shop.", "try": tries["log"], "box": "analogy"},
        {"h": "Work and wait", "q": "Where do the eight seconds go?", "next": "When does a queue get long?",
         "steps": [5, 7], "still": "7.96", "body": P1, "no_figure": "Three words with their numbers are a table. The film shows the queue.", "try": tries["split"]},
        {"h": "The wait explodes", "q": "When does a queue get long?", "next": "Which number belongs on the dashboard?",
         "steps": [8, 10], "still": "9.96", "body": P2, "figure": figs["queue"], "try": tries["queue"]},
        {"h": "p50 and p99", "q": "Which number belongs on the dashboard?", "next": "What if the app has ten servers?",
         "steps": [11, 12], "still": "12.96", "body": P3, "no_figure": "Three numbers and their questions are a table. The film shows the sorted payments.", "refs": refs["dynamo"], "try": tries["pct"]},
        {"h": "Add counts, not percentiles", "aside": {"title": "How does a real service count?", "body": "A small library in the service counts each request into the boxes of a histogram. In Java, this can be Micrometer. A second program, for example Prometheus, collects the counts again and again, for example each 15 seconds. A dashboard such as Grafana draws p50 and p99 from them."}, "q": "What if the app has ten servers?", "next": "Can a speed test miss a slow moment?",
         "steps": [13, 14], "still": "14.96", "body": P4, "figure": figs["pods"], "try": tries["pods"], "box": "mistake"},
        {"h": "A speed test that lies", "q": "Can a speed test miss a slow moment?", "next": "What if one page needs a hundred answers?",
         "steps": [15, 17], "still": "16.96", "body": P5, "figure": figs["omission"], "refs": refs["wrk2"], "try": tries["lying"]},
        {"h": "One page, one hundred answers", "q": "What if one page needs a hundred answers?", "next": "Build a histogram that adds up",
         "steps": [18, 23], "still": "18.96", "body": P6, "figure": figs["fan"], "refs": refs["tail"], "try": tries["fan"], "box": "world"},
    ]
