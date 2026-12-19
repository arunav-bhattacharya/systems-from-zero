"""Lesson found-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/found02.py

The running example: the card reader program of the cafe, from the lesson on data systems, now timed. The demos and
the lab are simulations on a seeded clock (labs/sim/src/*/kotlin/sfz/found/l02), so each run prints the same numbers.
Each number and each output in the text comes from a run on the test Mac (Apple M2 Max), from arithmetic checked with
Python on the test Mac, or from a source that the text names. The list is in brief/retrofit/found-02.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, sequence, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :sim:demo -Pmain={main} --console=plain -q"


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


def out(name):
    """The output of a demo, as the test Mac printed it (the runs are in the scratch folder of the writer)."""
    return "```text\n" + OUT[name].strip("\n") + "\n```"


D = f"{lab}/demo/kotlin/sfz/found/l02/demo/"
TAIL = "https://www.barroso.org/publications/TheTailAtScale.pdf"
WRK2 = "https://github.com/giltene/wrk2"
DYNAMO = "https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf"
SLO = "https://sre.google/sre-book/service-level-objectives/"
ALERT = "https://sre.google/workbook/alerting-on-slos/"

OUT = {
 "queue": """one worker, mean service time 10 ms, 1,000,000 requests per row
busy   formula S/(1-p)   measured mean   measured p99   in system   rate x mean
 50%           20 ms           20 ms           92 ms         1.0           1.0
 80%           50 ms           50 ms          231 ms         4.0           4.0
 90%          100 ms           99 ms          442 ms         9.1           8.9
 95%          200 ms          196 ms          924 ms        18.9          18.6
 99%         1000 ms          903 ms         3880 ms        89.3          89.4
90% busy, every request exactly 10 ms: mean 54 ms, p99 215 ms""",
 "pct": """pod   requests   mean    p50    p99
  0      10000     18     18     25
  1      10000     19     19     25
  2      10000     19     19     25
  3      10000     18     18     25
  4      10000     18     18     25
  5      10000     19     19     25
  6      10000     18     18     25
  7      10000     18     18     25
  8      10000     18     18     25
  9      10000    157     20    900

average of the ten p99s:  113 ms
p99 of all 100,000 requests: 900 ms
service mean 32 ms, p50 19 ms, p90 24 ms, p99.9 900 ms""",
 "lying": """-- quiet server
                               count        p50        p90        p99      p99.9        max
closed, timed from send        30000    0.51 ms    3.16 ms    6.23 ms    8.50 ms   10.82 ms
closed, timed from plan        30000    0.51 ms    3.16 ms    6.23 ms    8.50 ms   10.82 ms
open, fixed arrival rate       30000    0.51 ms    3.16 ms    6.23 ms    8.50 ms   10.82 ms
-- server frozen for 1.4 s at t=10 s
                               count        p50        p90        p99      p99.9        max
closed, timed from send        30000    0.54 ms    4.58 ms    9.02 ms   12.79 ms     1.40 s
closed, timed from plan        30000    0.54 ms     0.18 s     1.28 s     1.39 s     1.40 s
open, fixed arrival rate       30000    0.54 ms     0.18 s     1.28 s     1.39 s     1.40 s""",
 "fan": """leaves   slow requests   formula 1 - 0.99^N
     1            1.1%                 1.0%
    10            9.5%                 9.6%
   100           63.2%                63.4%
  1000          100.0%               100.0%

100 leaves                     p50       p99     p99.9   extra requests
no hedging                  1000 ms    1000 ms    1000 ms        0.0%
hedge after 15 ms             23 ms      30 ms    1000 ms        1.0%
hedge, slowness shared      1000 ms    1000 ms    1000 ms        1.0%""",
}

# ------------------------------------------------------------------ part 1
S0 = """Split the response time of a request into the work on it and the waiting. The waiting grows fast when the worker gets busy.

The response time is what the caller sees, from the send of the request to the answer. The service time is the part when something works on the request. The rest is time with no work: travel on the network, and time in a queue before a worker takes the request. In this course, latency is that waiting. Many people say latency for the full response time, so check the meaning on each dashboard.

Think of a post office with one clerk. The clerk serves one customer at a time, and customers come in at random. Sometimes two come in together, and one of them waits. A program has the same queues, and you cannot see them: a request waits for a connection, for a worker thread, for the disk.

Utilization is the share of time that the worker is busy. It is the requests each second times the service time. 50 requests a second at 10 ms each give 0.5. For one worker with random arrivals and random work, queueing theory gives the mean response time:

```text
mean response time = service time / (1 - utilization)
```

The box simulates one worker with 1,000,000 requests for each row, and 10 ms of work on average. On the test Mac, the mean was 20 ms at 50% busy, 99 ms at 90% and 903 ms at 99%. The p99, the time that 99 of 100 requests stay within, went from 92 ms to 3,880 ms. Each request needed the same work, and each one found more requests in front of it. With exactly 10 ms for each request, the mean at 90% busy was 54 ms: less waiting, the same steep curve.

Little's law ties the waiting to sizes. Take a system that keeps up with its work. The mean number of requests inside equals the arrival rate times the mean time inside: L = λ × W. At 2,000 payments a second and 50 ms each, 100 payments are inside at each moment. With a pool of 20 connections to the bank, 80 of them wait for a connection, and the bank never sees that wait. The last two columns of the box check the law.

Next action: run the box, and guess the mean at 95% busy before you read it."""

ROWS0 = [("50% busy", 20, "20 ms", "mint"), ("80% busy", 50, "50 ms", "mint"), ("90% busy", 99, "99 ms", "mint"),
         ("95% busy", 196, "196 ms", "mint"), ("99% busy", 903, "903 ms", "mint")]
L0 = ("Bar chart of the measured mean response time of one worker with 10 ms of work: 20 ms at 50% busy, 50 ms at 80%, "
      "99 ms at 90%, 196 ms at 95% and 903 ms at 99%.")
FIG0 = figure(
    "The work stays 10 ms, and the mean response time goes from 20 ms to 903 ms",
    "The mean response time of one worker at five levels of busy, 1,000,000 simulated requests each.",
    bars(ROWS0, 903, L0, 2), bars(ROWS0, 903, L0, 2, wide=False),
    "QueueDemo on the test Mac, a seeded simulation, so each run prints the same numbers. The rule S / (1 - utilization) "
    "gives 20, 50, 100, 200 and 1000 ms.")

# ------------------------------------------------------------------ part 2
S1 = """Report percentiles, not the mean. And never average the percentiles of several servers: add their histograms, then read the percentile.

Here are ten response times in ms, sorted:

```text
12  13  13  14  15  15  16  18  22  940
```

The mean is 107.8 ms, and no request took a time near it. The median, also called p50, is the middle value: 15 ms. A percentile is the time that a given share of requests stayed within. The p99 is the time that 99% of requests were at or below. The high percentiles describe the tail, the slow end. Ten values cannot give a p99, because a p99 needs thousands of values.

Why care about 1 request in 100? The Dynamo paper of Amazon (2007) says that Amazon states its service targets at the p99.9. A target on the mean or the median does not cover the customers with the most data. Not measured: that fact comes from the paper, read for this lesson.

In the box, ten pods share the requests. Nine answer in 12 to 25 ms. The tenth shares its computer with a noisy program, and 15% of its requests take 900 ms. On the test Mac, the average of the ten p99s was 113 ms. The p99 of all 100,000 requests was 900 ms. The slow requests of pod 9 are 1.5% of all requests, and a p99 leaves out only the slowest 1%.

A histogram keeps counts instead of percentiles. It splits the times into buckets and counts the requests in each bucket. Counts add up, so the histograms of ten pods add, bucket by bucket, into the histogram of all requests. The lab builds one with buckets that grow by about 2% each. Then each value that it reports is within 1% of a recorded value. The code of the lab needs 1,101 buckets for 1 µs to one hour.

Next action: run the box, and write your guess for the true p99 before the last lines print."""

ROWS1 = [("p99, all requests", 900, "900 ms", "lilac"), ("Average of 10 p99s", 113, "113 ms", "lilac"),
         ("Mean, all requests", 32, "32 ms", "lilac"), ("p50, all requests", 19, "19 ms", "lilac")]
L1 = ("Bar chart for 100,000 requests on ten pods: the p99 of all requests is 900 ms, the average of the ten p99s is "
      "113 ms, the mean is 32 ms and the p50 is 19 ms.")
FIG1 = figure(
    "The average of ten p99s says 113 ms, and the p99 of all requests is 900 ms",
    "Four numbers from the same 100,000 requests on ten pods, in ms.",
    bars(ROWS1, 900, L1, 0), bars(ROWS1, 900, L1, 0, wide=False),
    "PercentileDemo on the test Mac, a seeded simulation. Pod 9 sends 15% of its requests to 900 ms; that is 1.5% of "
    "all requests.")

# ------------------------------------------------------------------ part 3
S2 = """Time each request from the moment when it had to leave, and send on a schedule. A load test that waits for each answer hides a pause of the server.

The box runs a load test on a simulated server with one worker. The usual tester opens 10 connections. Each connection sends a request, waits for the answer, records the time, and sends the next, at 100 requests a second. That is 1,000 requests a second in total. On a quiet server, the p99 was 6.23 ms.

Then the server freezes for 1.4 s, as a long garbage collection pause can do. The same tester gave a p99 of 9.02 ms. Only the max, 1.40 s, showed the pause. Real customers do not wait for each other: at 1,000 a second, 1,400 requests come in during the pause.

Why did the tester miss them? It stopped sending. Each of its 10 connections had one request out, waited 1.4 s, and recorded one slow time. The requests that it planned for the pause went out late, after the server woke up. Each one got its time from the late send. Gil Tene, the author of wrk2, calls this coordinated omission: the tester and the server agree not to measure the bad moment.

A tester that waits for each answer follows a closed model. A tester that sends at a fixed rate, whatever the server does, follows an open model. Customers act like an open model. Two fixes work:

1. Send on a schedule, in an open model.
2. Keep the closed loop, and time each request from its planned send.

In the box, both fixes gave a p99 of 1.28 s. The wrk2 README shows the same on a real web server with a 1.4 s pause. The p99 was 1.27 s with the correction, and 6.04 ms without it. Not measured here: those two numbers come from the README, read for this lesson.

One habit catches coordinated omission in a report: read the max next to the p99. A max far above a calm p99 is its mark.

Next action: run the box, and find the one column where the closed test shows the pause."""


def fig2(wide):
    return sequence(
        "Sequence with three parties: the closed tester sends one request on each connection, and the server freezes "
        "for 1.4 s. Customers send 1,400 requests on time, and each waits up to 1.4 s. The closed tester gets 10 slow "
        "answers, then sends its planned requests late, and times them from the late send, so they look fast.",
        [(("Closed tester", "Tester"), "sky"), ("Server", "mint"), ("Customers", "peach")],
        [("call", 0, 1, ("1 request on each connection", "10 requests")),
         ("note", 1, "frozen 1.4 s", "stone"),
         ("call", 2, 1, ("1,400 requests on time", "1,400 on time")),
         ("reply", 1, 2, ("each waits up to 1.4 s", "wait up to 1.4 s")),
         ("reply", 1, 0, ("10 slow answers", "10 slow")),
         ("call", 0, 1, ("planned requests, late", "late sends")),
         ("reply*", 1, 0, ("timed from the late send", "fast times"))], wide=wide)


FIG2 = figure(
    "During the freeze, the closed tester sends nothing, and its late requests look fast",
    "The messages around a freeze of 1.4 s, from the top to the bottom.",
    fig2(True), fig2(False),
    "LyingLoadTestDemo on the test Mac, a simulated clock. The p99 was 9.02 ms timed from the send, and 1.28 s timed "
    "from the plan or in the open model. The max was 1.40 s for each tester.")

# ------------------------------------------------------------------ part 4 (the video "tail-fanout" sits here)
S3 = """A request that waits for 100 answers is slow when any one of them is slow. So the rare tail of one leaf becomes the usual case.

The home screen of the café app asks 100 leaves for a piece each, at the same time, and waits for all of them. A leaf is a small service, or a shard of a database. A leaf answers in 5 to 15 ms, but 1 time in 100 it takes a full second. A tray of 100 sandwiches goes out only when the last sandwich is on it, and the screen works the same way.

The chance that all 100 leaves are fast is 0.99 to the power 100, which is 0.366. So 63% of screens take a second. A request that starts many requests behind it is a fan-out, and this effect is tail latency amplification. On the test Mac, the box gave 1.1% slow screens with 1 leaf, 9.5% with 10, 63.2% with 100 and 100.0% with 1,000.

Dean and Barroso give the same sums in "The Tail at Scale" (2013). In a real Google service, one leaf finished within 10 ms at the p99. The wait for all leaves was 140 ms at the p99. So a leaf needs a much stricter target than the screen. For 1% slow screens with 100 leaves, each leaf can be slow only 0.01% of the time.

Stop the wait for the unlucky leaf. A hedged request sends a second copy of a slow request to a replica, and the first answer wins. The paper sends the hedge after the p95 of the leaf, so about 5% more requests go out. In its BigTable test, a hedge after 10 ms cut the p99.9 from 1,800 ms to 74 ms, with 2% more requests. Not measured: the paper numbers. In the box, a hedge after 15 ms gave a p99 of 30 ms with 1.0% more requests.

A hedge needs two conditions:

1. The replicas are slow for separate reasons. With a shared cause, such as one bad release on each replica, the hedge is slow too: the box gave a p99 of 1000 ms.
2. The request is safe to run twice, which is idempotent. A read is. A card payment is idempotent only with an idempotency key that the bank checks.

Next action: run the box, and guess the share of slow screens with 100 leaves."""

ROWS3 = [("1,000 leaves", 100, "100.0%", "sky"), ("100 leaves", 63.2, "63.2%", "sky"),
         ("10 leaves", 9.5, "9.5%", "sky"), ("1 leaf", 1.1, "1.1%", "sky")]
L3 = ("Bar chart of the share of slow screens when each leaf is slow 1 time in 100: 100.0% with 1,000 leaves, 63.2% "
      "with 100, 9.5% with 10 and 1.1% with 1.")
FIG3 = figure(
    "With 100 leaves, 63% of screens wait for one slow leaf",
    "The share of screens that take a second, when each leaf is slow 1 time in 100.",
    bars(ROWS3, 100, L3, 1), bars(ROWS3, 100, L3, 1, wide=False),
    "FanOutDemo on the test Mac, a seeded simulation. The formula 1 - 0.99^N gives 1.0%, 9.6%, 63.4% and 100.0%.")

# ------------------------------------------------------------------ part 5
S4 = """Write the latency target as a promise: an exact measurement, a target over a window, and the number of failures that the promise allows.

The Google SRE book gives the names that most teams use:

- A service level indicator (SLI) is a measurement, defined exactly. For example: the share of card payments that get a good answer within 300 ms, measured at the load balancer.
- A service level objective (SLO) is a target for an SLI: 99.9% of card payments are good over 30 days.
- A service level agreement (SLA) is a contract with consequences when you miss the SLO. With no consequence, it is an SLO.

The place of the measurement is part of the SLI. At the load balancer, you see the waiting in queues and on the network. Inside one server, you do not.

The 0.1% that can go wrong is the error budget. Over 30 days, 99.9% allows 43.2 minutes of full outage, 99.99% allows 4.32 minutes, and 99.999% allows 26 seconds. The budget changes an argument into arithmetic. If the team used little of it, it can ship the risky change. If the budget is almost gone, it fixes things first.

The burn rate tells you when to wake a person. It compares the speed at which the budget goes with the speed that spends all of it at the end of the window. A burn rate of 1 spends the budget in 30 days. A full outage has a burn rate of 1,000, and it spends a 99.9% budget in 43.2 minutes. The SRE Workbook recommends these alerts for a 99.9% SLO:

| Alert | Long window | Short window | Burn rate | Budget used |
|---|---|---|---|---|
| Page | 1 hour | 5 minutes | 14.4 | 2% |
| Page | 6 hours | 30 minutes | 6 | 5% |
| Ticket | 3 days | 6 hours | 1 | 10% |

The short window stops the alert soon after the problem stops. The Workbook also shows the plain way fail. An alert on each 10-minute window over 0.1% errors can fire 144 times a day, and the SLO still holds. Not measured: the alert numbers come from the SRE Workbook. The budget minutes are arithmetic, checked with Python on the test Mac.

Next action: do the box, and spend an error budget by hand."""

ROWS4 = [("99.9%", 43.2, "43.2 min", "butter"), ("99.99%", 4.32, "4.32 min", "butter"),
         ("99.999%", 0.432, "26 s", "butter")]
L4 = ("Bar chart of the error budget of 30 days as minutes of full outage: 43.2 minutes for 99.9%, 4.32 minutes for "
      "99.99% and 26 seconds for 99.999%.")
FIG4 = figure(
    "Each extra nine cuts the error budget of a month by ten times",
    "The error budget of 30 days, as minutes of full outage, for three targets.",
    bars(ROWS4, 43.2, L4, 0), bars(ROWS4, 43.2, L4, 0, wide=False),
    "Arithmetic: (1 - target) × 43,200 minutes, checked with Python on the test Mac.")

BUDGET = """The payments program promises 99.95% good requests over 30 days.
It handles a steady 1,200 requests a second.

1. How many failed requests does the budget of the month allow?
2. A bad release makes 3% of requests fail for 20 minutes, and then the team
   puts the old version back. What burn rate is that, and how much of the budget did it use?
3. Does the one-hour page (burn rate 14.4 over the last hour and the last 5 minutes)
   fire before the old version is back? When?
"""

EXPECT4 = """1. 30 days are 2,592,000 seconds, so the program handles 3,110,400,000 requests. 0.05% of them is 1,555,200 failed requests. A full outage spends it in 21.6 minutes.
2. 3% that fail against 0.05% that may fail is a burn rate of 60. In 20 minutes the program handled 1,440,000 requests, and 43,200 of them failed: 2.8% of the budget of the month.
3. Over the one-hour window, the burn rate grows by 1 for each minute of the incident (60 × minutes / 60). It passes 14.4 after 14.4 minutes, and the 5-minute window is at 60 by then. So the page fires at about 14 minutes, before the old version is back at 20. The 6-hour page needs 36 minutes at this rate, so it does not fire.

Each number is arithmetic, checked with Python on the test Mac."""

# ------------------------------------------------------------------ the record
L = {
 "id": "found-02",
 "format": 2,
 "title": "Latency, percentiles and the tail",
 "minutes": 65,
 "goal": "By the end, you can split a response time into work and waiting, and read percentiles from a histogram. You can catch a load test that hides a pause. You can also predict the tail of a fan-out, and turn a latency target into an error budget.",
 "before": [
  {"id": "found-01", "idea": "Operational work reads a few records by key, and the app needs each answer in milliseconds."}
 ],
 "warmup": {
  "q": "One worker needs 10 ms of work for each payment. At 50% busy, a payment takes 20 ms on average, with the wait in the queue. At 90% busy, each payment still needs 10 ms of work. What is the mean time of a payment now?",
  "options": ["About 22 ms, because the work stays the same",
              "About 36 ms, because 1.8 times the payments take 1.8 times the time",
              "About 100 ms",
              "About 1 second"],
  "answer": 2,
  "why": "On the test Mac, QueueDemo measured 20 ms at 50% busy and 99 ms at 90% busy, with 1,000,000 simulated requests each. The rule for one worker is S / (1 - utilization): 10 / 0.1 = 100 ms. A full second comes at 99% busy."
 },
 "sections": [
  {"h": "Where a payment's time goes: work, waiting and a busy worker", "body": S0, "figure": FIG0,
   "try": {"title": "Push a queue towards 100% busy", "minutes": 4,
    "steps": ["From the `labs` folder, run the demo with the command of the box.",
              "Before you read the output, guess the mean and the p99 at 95% busy.",
              "Compare the last two columns: the requests inside, and the rate times the mean time."],
    "code": kt(D + "QueueDemo.kt", "sfz.found.l02.demo.QueueDemoKt"),
    "expect": out("queue") + "\n\nThe measured means follow `S/(1-p)`. The 99% row is a little low, because at 99% busy the queue swings so far that 1,000,000 requests do not average it out. The p99 is 4 to 5 times the mean in each row. The last two columns agree, as Little's law says. The simulation has a fixed seed, so you get the same numbers."}},
  {"h": "Why the average hides the slow payments: percentiles", "body": S1, "figure": FIG1,
   "refs": [{"title": "DeCandia and others: Dynamo, Amazon's highly available key-value store (SOSP 2007)", "url": DYNAMO, "kind": "read"}],
   "try": {"title": "Average ten p99s, then do it correctly", "minutes": 3,
    "steps": ["From the `labs` folder, run the demo with the command of the box.",
              "Before the last three lines print, write your guess for the p99 of all 100,000 requests.",
              "Compare the p50 of pod 9 with the p50 of the other pods."],
    "code": kt(D + "PercentileDemo.kt", "sfz.found.l02.demo.PercentileDemoKt"),
    "expect": out("pct") + "\n\nThe p50 of pod 9 is 20 ms, as for the others: most of its requests are fast. Its slow 15% are 1.5% of all requests, more than the 1% that a p99 leaves out. So the true p99 is 900 ms, and the average of the p99s says 113 ms. The mean of 32 ms hides the problem. The data has a fixed seed, so you get the same numbers."}},
  {"h": "A speed test that lies: coordinated omission", "body": S2, "figure": FIG2,
   "refs": [{"title": "wrk2 README: coordinated omission", "url": WRK2, "kind": "docs"}],
   "try": {"title": "Run the load test that lies", "minutes": 4,
    "steps": ["From the `labs` folder, run the demo with the command of the box.",
              "Before you read the second block, guess the p99 of the closed test with the freeze.",
              "In the second block, find the column where the closed test, timed from the send, shows the pause."],
    "code": kt(D + "LyingLoadTestDemo.kt", "sfz.found.l02.demo.LyingLoadTestDemoKt"),
    "expect": out("lying") + "\n\nWith a quiet server, the three testers agree. With the freeze, the closed test timed from the send hides it in each column except the max. Timed from the plan, the same closed test agrees with the open one. The p90 of 0.18 s is the backlog: after the freeze, the one worker needs time to catch up with 1,400 waiting requests. The clock is simulated, so the run takes less than a second and prints the same numbers each time."}},
  {"h": "When one screen waits for a hundred answers: fan-out and the tail", "body": S3, "figure": FIG3,
   "refs": [{"title": "Dean and Barroso: The Tail at Scale (CACM, 2013)", "url": TAIL, "kind": "read"}],
   "try": {"title": "Fan out, then hedge", "minutes": 4,
    "steps": ["From the `labs` folder, run the demo with the command of the box.",
              "Before it prints, guess the share of slow screens with 100 leaves.",
              "Read the last row. Find why the hedge does not help there."],
    "code": kt(D + "FanOutDemo.kt", "sfz.found.l02.demo.FanOutDemoKt"),
    "expect": out("fan") + "\n\nWith 100 leaves, even the median screen takes a second. A hedge after 15 ms sends 1.0% more requests, and the p99 goes down to 30 ms. The p99.9 stays at a second, because sometimes both copies are slow. When the slowness is shared, the hedge is as slow as the first try, and the extra 1.0% buys nothing. The simulation has a fixed seed, so you get the same numbers."}},
  {"h": "Turning the slow end into a promise: targets and error budgets", "body": S4, "figure": FIG4,
   "refs": [{"title": "Google SRE book: Service level objectives", "url": SLO, "kind": "read"},
            {"title": "Google SRE Workbook: Alerting on SLOs", "url": ALERT, "kind": "read"}],
   "try": {"title": "Spend an error budget by hand", "minutes": 5,
    "steps": ["Read the case in the box.",
              "Answer the three questions on paper.",
              "Compare your answers with the expected result."],
    "code": {"lang": "text", "title": "the case", "src": BUDGET},
    "expect": EXPECT4}}
 ],
 "analogy": "A post office has one clerk, and customers come in at random. On a quiet morning, most customers wait two or three minutes. When the clerk is busy almost all the time, the queue grows, and some customers wait twenty minutes while the average still looks fine. The clerk is one worker, each customer is one request, and the wait at the door is the queue.\n\nThe picture breaks in two places. A program has many queues that nobody can see. Also, a customer never stops coming in because the clerk is slow, but a closed load tester does.",
 "in_your_world": "You meet these numbers on each latency dashboard. A Grafana panel that averages the p99 of each pod shows a number that no request had; plot the p99 of the summed histogram buckets. A load test whose threads each wait for the answer is a closed model, so check its max next to its p99. When a service calls many services for one page, give each one a stricter target than the page.",
 "mistake": "The usual mistake is to average percentiles: the p99 of each pod, the p99 of each minute, or the p99 of each region. The result is not the p99 of any set of requests, and it can be far too low or far too high. Keep histograms, add their counts, and read the percentile from the sum.",
 "worked": {
  "title": "Read the p99 of two servers from their histograms",
  "steps": [
   {"say": "Two servers report histograms with six buckets. A bucket has the label of the largest time that it holds, in ms. Server A handled 10,000 requests, and server B handled 2,000.", "lang": "text",
    "code": "bucket (ms)   <=10   <=20   <=50  <=100  <=500  <=1000   total\nserver A      4000   5800    150     40     10      0   10000\nserver B       300   1400    200     40     20     40    2000"},
   {"say": "The p99 of one server is the bucket where the running total reaches 99% of its count. Server A needs rank 9,900, and server B needs rank 1,980.", "lang": "text",
    "code": "A: rank 9,900  -> 4000, 9800, 9950                 -> p99 <= 50 ms\nB: rank 1,980  -> 300, 1700, 1900, 1940, 1960, 2000 -> p99 <= 1000 ms"},
   {"say": "The average of the two is 525 ms. It ignores that server B has one sixth of the requests, and two percentiles cannot give the true answer.", "lang": "text",
    "code": "(50 + 1000) / 2 = 525 ms    <- not a p99 of anything"},
   {"say": "Add the counts, bucket by bucket, and read the p99 of the sum. The rank is ceil(0.99 × 12,000) = 11,880, in the 100 ms bucket.", "lang": "text",
    "code": "sum           4300   7200    350     80     30     40   12000\nrank 11,880 -> 4300, 11500, 11850, 11930 -> p99 <= 100 ms"},
   {"say": "So the true p99 is between 50 and 100 ms, not 525 ms. With buckets this wide, you know only the range. Buckets that grow by 2% narrow it to 1%.", "lang": "text",
    "code": "true p99 in (50 ms, 100 ms]"}
  ]
 },
 "lab": {
  "title": "Build a histogram that merges, and catch a load test that lies",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/found/l02/LogHistogram.kt", f"{lab}/main/kotlin/sfz/found/l02/LoadTest.kt", f"{lab}/main/kotlin/sfz/found/l02/FanOut.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.found.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 19 tests failed with `NotImplementedError`.",
   "In `LogHistogram.kt`, read `bucketIndex` and `bucketValue`. Write `record`, `quantile` and `merge`. The 7 tests of `LogHistogramTest` pass.",
   "In `LoadTest.kt`, read `PausingServer` and `closedLoop`. Write `openLoop`: request i goes out at `i * 1_000_000 / ratePerSec` µs.",
   "Run `LyingLoadTestTest`. Through the freeze, the p99 of the closed loop stays under 10 ms, and the p99 of your open loop goes over a second.",
   "In `FanOut.kt`, write `rootLatency`: the time of each leaf, with or without a hedge, and the slowest of them. Run all the tests until they pass."
  ],
  "hints": [
   "`quantile`: return 0 if `count == 0L`. Else take `rank = maxOf(1L, ceil(q * count).toLong())`, add `counts[i]` from 0, and at the first total that reaches `rank` return `minOf(bucketValue(i), max)`.",
   "`openLoop`: use a `Long` i. With an `Int` i, `i * 1_000_000` passes the largest `Int` after 2,147 requests and turns negative.",
   "`rootLatency`: a leaf gets a hedge only when `hedgeAfter != null && c.first > hedgeAfter`. Its time is then `minOf(c.first, hedgeAfter + c.second)`."
  ],
  "done_when": "All 19 tests in `LogHistogramTest`, `LyingLoadTestTest` and `FanOutTest` pass."
 },
 "drill": {
  "title": "The sums of the tail, from memory",
  "minutes": 5,
  "prompt": "Close your notes. (1) A leaf is slow 1% of the time: what share of requests is slow with 10, 100 and 1,000 leaves? (2) How rarely can each leaf be slow, so that only 1% of requests with 100 leaves are slow? (3) Write the mean response time of one worker at utilization ρ, and its value at 90% busy for 10 ms of work. (4) Write Little's law, and use it for 400 requests a second at 120 ms each. Then compare with the answer.",
  "answer": {"lang": "text", "src": "(1) P(slow) = 1 - 0.99^N\n    N = 10:     about 9.6%\n    N = 100:    about 63.4%\n    N = 1,000:  almost 100%\n(2) 1 - (1 - p)^100 = 0.01  ->  p = about 0.0001\n    each leaf can be slow 0.01% of the time\n(3) W = S / (1 - ρ)\n    10 ms / (1 - 0.9) = 100 ms\n(4) L = λ × W\n    400 per second × 0.12 s = 48 requests inside\n"}
 },
 "recap": [
  "The response time is the work plus the waiting. The waiting grows like 1 / (1 - utilization): 10 ms of work took 99 ms at 90% busy.",
  "Report percentiles, and add histograms to combine servers: the average of ten p99s said 113 ms, and the true p99 was 900 ms.",
  "A load test that waits for each answer hides a pause, so send on a schedule and time each request from its planned send.",
  "With 100 leaves, 63% of screens wait for a slow leaf, and a hedge helps when the replicas are slow for separate reasons.",
  "An SLO is a target for a measurement over a window. Its error budget and burn rate tell the team when to slow down and when to wake a person."
 ],
 "quiz": [
  {"q": "Ten servers get equal shares of the requests. Their p99s are 20, 22, 21, 19, 25, 20, 23, 21, 22 and 400 ms. What is the p99 of all requests?",
   "options": ["59.3 ms, the average of the ten p99s",
               "21.5 ms, the median of the ten p99s",
               "Unknown: add their histograms and read it from the sum",
               "400 ms, the p99 of the slowest server"],
   "answer": 2,
   "why": "Percentiles do not combine. The p99 of all requests depends on the share of slow requests, and ten p99s do not give it. In the demo of part 2, a slow pod of this kind gave 900 ms in the sum. The average of the p99s said 113 ms."},
  {"q": "A load test with 50 threads, each in a loop of send, wait and record, reports a p99 of 12 ms. In production, the p99 is 900 ms around garbage collection pauses. What is the most likely cause?",
   "options": ["The production traffic is heavier than the test traffic",
               "The test is a closed model, and it stopped sending during the pauses",
               "The clock of the test computer runs slow",
               "A p99 has no meaning below 100,000 requests"],
   "answer": 1,
   "why": "Each of the 50 threads has one request out during a pause, and it records one slow time. Then it sends its planned requests late and times them from the late send. That is coordinated omission. In the demo of part 3, the closed test gave 9.02 ms through a 1.4 s freeze."},
  {"q": "A screen asks 20 services at the same time and waits for all of them. Each service is slower than 500 ms in 0.5% of its answers, for separate reasons. What share of screens takes longer than 500 ms?",
   "options": ["About 0.5%", "About 1%", "About 10%", "About 50%"],
   "answer": 2,
   "why": "The screen is slow if any answer is slow: 1 - 0.995^20 = 0.095, about 9.5%. Each service is fast 99.5% of the time, but the screen needs all 20 to be fast at the same time."},
  {"q": "The payments program promises 99.9% good requests over 30 days. A bad release makes each request fail for 10 minutes. How much of the error budget of the month did that use?",
   "options": ["About 23%", "About 2%", "About 10%", "All of it"],
   "answer": 0,
   "why": "The budget is 0.1% of 30 days, 43.2 minutes of full outage. 10 minutes of full outage is 10 / 43.2 = 23% of the budget."},
  {"q": "Where does a target such as \"99% of requests answered within 300 ms\" fit best?",
   "options": ["The nightly batch job that pays each shop",
               "The lookup of one payment by its id for the card reader",
               "A query that scans two years of payments for a report",
               "The rebuild of a cache from the payments log"],
   "answer": 1,
   "why": "A latency target in milliseconds fits operational work: a few records by key, and a person who waits. The batch job, the report and the rebuild read the full history, and their target is a finish time, not a p99 in milliseconds.",
   "from": "found-01"}
 ],
 "terms": [
  {"term": "Response time", "plain": "The time that the caller waits, from the send of the request to the answer."},
  {"term": "Latency", "plain": "In this course, the waiting part of the response time: travel and time in a queue."},
  {"term": "Utilization", "plain": "The share of time that a worker is busy: the requests each second times the service time."},
  {"term": "Percentile (p50, p99)", "plain": "The time that a given share of requests stayed within. The p50 is the median, and the p99 describes the tail."},
  {"term": "Histogram", "plain": "Counts of the requests in each range of times. The histograms of several servers add up."},
  {"term": "Coordinated omission", "plain": "A load test that stops sending while the server stalls, and so hides the stall."},
  {"term": "Hedged request", "plain": "A second copy of a slow request to a replica, after a delay. The first answer wins."},
  {"term": "Error budget", "plain": "The failures that an SLO allows, such as 0.1% of requests for a 99.9% target."}
 ],
 "explain_back": {
  "prompt": "A teammate shows a load test report with a p99 of 8 ms, and says that the payments program is ready for the holiday rush. Explain what you check before you trust it.",
  "answer": "First, the model of the load: if each connection waits for its answer before it sends the next request, the test stops sending during a pause, so I look at the max next to the p99. Second, the busy level: the waiting grows like 1 / (1 - utilization), so a p99 at 50% busy says little about 90%. Third, how the servers were combined: the histograms must be added, not the p99s averaged. Last, the fan-out: a page that waits for many requests has a much worse p99 than each request."
 },
 "deeper": {
  "minutes": 8,
  "body": "Tied requests go one step past hedges. In \"The Tail at Scale\", the client puts the request in the queue of two servers, and each server knows about the other. The first server that starts the work cancels the copy on the other server.\n\nA service can also be too reliable. The Google SRE book tells how the Chubby lock service took a planned outage in a quarter where it did better than its SLO. Then the services that depended on it found their hidden dependency early.\n\nThe wrk2 README explains how wrk2 sends at a constant rate and records each time from the planned send. It also says that HdrHistogram can correct for coordinated omission when the expected interval between requests is known."
 },
 "sources": [
  {"title": "Dean and Barroso: The Tail at Scale, Communications of the ACM 56(2), 2013", "url": TAIL},
  {"title": "wrk2: a constant throughput, correct latency recording HTTP benchmarking tool", "url": WRK2},
  {"title": "Google SRE Workbook: Alerting on SLOs", "url": ALERT},
  {"title": "Google SRE book: Service level objectives", "url": SLO},
  {"title": "DeCandia and others: Dynamo, Amazon's highly available key-value store (SOSP 2007)", "url": DYNAMO}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/found02_stage.py)
from found02_stage import STAGE
L["stage"] = STAGE
dest = ROOT / "content/lessons/found-02.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest)
