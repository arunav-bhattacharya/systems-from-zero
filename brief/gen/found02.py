"""Lesson found-02, the page of the film "Latency" (brief/FILM.md). Run: python3 brief/gen/found02.py

The running example is the one of the film: the log of one hundred payments, 98 quick ones and two of eight seconds. The demos and the lab are
simulations on a seeded clock (labs/sim/src/*/kotlin/sfz/found/l02), so each run prints the same numbers. Each output is from a run on Linux,
December 2026 (brief/runs/found-02), or from arithmetic, or from a source that the text names.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
import found02_figs as F
from found02_parts import ANALOGY, sections
from found02_stage import STAGE

lab = "labs/sim/src"
D = f"{lab}/demo/kotlin/sfz/found/l02/demo/"
TAIL = "https://www.barroso.org/publications/TheTailAtScale.pdf"
WRK2 = "https://github.com/giltene/wrk2"
DYNAMO = "https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf"


def kt(name):
    """A demo of the lab, read from disk, with the command that runs it."""
    return {"lang": "kotlin", "title": name + ".kt", "src": (ROOT / (D + name + ".kt")).read_text(), "file": D + name + ".kt",
            "run": f"./gradlew :sim:demo -Pmain=sfz.found.l02.demo.{name}Kt --console=plain -q"}


def sh(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


def out(name):
    return "```text\n" + OUT[name].strip("\n") + "\n```"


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


RUN = "From the `labs` folder, run the demo with the command of the box."
TRIES = {
 "log": {"title": "Make the log, and find the slow payment", "minutes": 3,
  "steps": ["Open a terminal and paste the box. It makes a folder `latency` and the file `payments.log`.", "Read the last line: the payment of Sarah.", "Search the other slow one: `grep ms=8000 payments.log`."],
  "code": sh("terminal", """
mkdir -p ~/latency && cd ~/latency
for i in $(seq -w 1 100); do
  ms=50
  if [ "$i" = 042 ] || [ "$i" = 077 ]; then ms=8000; fi
  echo "pay-$i work=50 wait=$((ms - 50)) ms=$ms"
done > payments.log
grep pay-042 payments.log
"""),
  "expect": "```text\npay-042 work=50 wait=7950 ms=8000\n```\n\nThe second slow payment is `pay-077`."},
 "split": {"title": "How much of the time is work?", "minutes": 2,
  "steps": ["Guess first: which part of all the time of the 100 payments is work?", "Run the box. It adds the two columns of the log."],
  "code": sh("terminal", """
cd ~/latency
awk -F'[= ]' '{work += $3; wait += $5} END {print work, wait}' payments.log
"""),
  "expect": "```text\n5000 15900\n```\n\nOnly 5,000 of 20,900 ms are work. The wait of two payments is three times as long as the work of all 100."},
 "queue": {"title": "Push a worker towards 100%", "minutes": 4,
  "steps": [RUN, "Guess the mean and the p99 at 95% before you read the output.", "Compare the last two columns: the requests inside, and the rate times the mean time."],
  "code": kt("QueueDemo"),
  "expect": out("queue") + "\n\nThe means follow the formula. The p99 is four to five times the mean in each row. The last two columns agree, as Little's law says. You get the same numbers, because the random numbers start at a fixed value."},
 "pct": {"title": "Average, p50 and p99 with three commands", "minutes": 3,
  "steps": ["Run the box. The first command takes the times out of the log.", "Compare the output with the table above.", "Change one line of `times.txt` from 8000 to 50, and run the last command again. What does the p99 say now?"],
  "code": sh("terminal", """
cd ~/latency
cut -d= -f4 payments.log > times.txt
awk '{sum += $1} END {print sum / NR}' times.txt
sort -n times.txt | sed -n '50p;99p'
"""),
  "expect": "```text\n209\n50\n8000\n```\n\nWith one slow payment in 100, the p99 says 50. So 100 values are not enough: one payment changes the answer."},
 "pods": {"title": "The average of ten p99 values", "minutes": 3,
  "steps": [RUN, "Before you read the last three lines, write your guess for the p99 of all requests. (The output calls a server a pod.)", "Compare the p50 of pod 9 with the p50 of the others."],
  "code": kt("PercentileDemo"),
  "expect": out("pct") + "\n\nThe p50 of pod 9 looks normal, because most of its requests are quick. Its slow ones are 1.5% of all requests, so the real p99 is 900 ms."},
 "lying": {"title": "Run the load test that lies", "minutes": 4,
  "steps": [RUN, "Before you read the second block, guess the p99 of the first test with the pause. (The output calls a test that waits `closed`.)", "Find the one column in which this test shows the pause."],
  "code": kt("LyingLoadTestDemo"),
  "expect": out("lying") + "\n\nWith a quiet server, the three tests agree. With the pause, the first test shows it only in the last column. The clock is simulated, so the run needs less than a second."},
 "fan": {"title": "Ask one hundred services, then ask a second server", "minutes": 4,
  "steps": [RUN, "Guess the share of slow pages with 100 services. (The output calls a service a leaf.)", "Read the last row. Why does the second request not help there?", "Clean up: `rm -r ~/latency`."],
  "code": kt("FanOutDemo"),
  "expect": out("fan") + "\n\nWith 100 services, even the page in the middle needs a second. The second request after 15 ms costs 1.0% more requests. In the last row both servers are slow for the same reason, so it buys nothing."},
}
REFS = {
 "dynamo": [{"title": "DeCandia and others: Dynamo, Amazon's highly available key-value store (SOSP 2007)", "url": DYNAMO, "kind": "read"}],
 "wrk2": [{"title": "wrk2 README: coordinated omission", "url": WRK2, "kind": "docs"}],
 "tail": [{"title": "Dean and Barroso: The Tail at Scale (CACM, 2013)", "url": TAIL, "kind": "read"}],
}
FIGS = {"queue": F.FIG0, "pods": F.FIG1, "omission": F.FIG2, "fan": F.FIG3}

L = {
 "id": "found-02",
 "format": 2,
 "title": "Latency, percentiles and the tail",
 "film": "found-02",
 "terminal": {"dir": "latency"},
 "minutes": 60,
 "lead": "Sarah waits eight seconds for a payment, and the dashboard says 0.2 seconds on average. Both numbers are true. Ninety-eight quick payments hide the two slow ones.",
 "goal": "By the end, you can split a response time into work and wait, and read p50 and p99. You can also add the numbers of many servers, and catch a speed test that hides a pause.",
 "before": [
  {"id": "found-01", "idea": "Each record has a key. With an index, the program finds one record in much less than a millisecond."}
 ],
 "warmup": {
  "q": "One worker needs 10 ms of work for each payment. At 50% busy, a payment takes 20 ms on average, with the wait in the queue. At 90% busy, each payment still needs 10 ms of work. What is the mean time of a payment now?",
  "options": ["About 22 ms, because the work stays the same",
              "About 36 ms, because 1.8 times the payments take 1.8 times the time",
              "About 100 ms",
              "About 1 second"],
  "answer": 2,
  "why": "Our run of QueueDemo measured 20 ms at 50% busy and 99 ms at 90% busy, with 1,000,000 simulated requests each. The rule for one worker is S / (1 - utilization): 10 / 0.1 = 100 ms. A full second comes at 99% busy."
 },
 "sections": sections(FIGS, TRIES, REFS),
 "analogy": ANALOGY,
 "in_your_world": "You meet these numbers on each latency dashboard. A Grafana panel that averages the p99 of each pod shows a number that no request had; plot the p99 of the summed histogram buckets. A load test whose threads each wait for the answer is a closed model, so check its max next to its p99. When a service calls many services for one page, give each one a stricter target than the page.",
 "mistake": "The usual mistake is to average percentiles: the p99 of each pod, the p99 of each minute, or the p99 of each region. The result is not the p99 of any set of requests, and it can be far too low or far too high. Keep histograms, add their counts, and read the percentile from the sum.",
 "compare": {
  "title": "The same pause, two tests",
  "a": {"label": "Waits for each answer: p99 9 ms", "lang": "kotlin", "title": "hides the pause",
        "src": "while (running) {\n    val start = now()\n    send()            // waits for the answer\n    record(now() - start)\n}"},
  "b": {"label": "Sends by the clock: p99 1.28 s", "lang": "kotlin", "title": "shows the pause",
        "src": "for (i in 0 until count) {\n    val planned = begin + i * gap\n    at(planned) {\n        send()\n        record(now() - planned)\n    }\n}"},
  "note": "A sketch of the two loops, not a file of the lab. The left one starts its clock when it sends, and it sends only after the last answer. The right one has a plan. A request that is late is late from its planned time."
 },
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
   "Run the tests from the `labs` folder. In the start state, all 19 tests fail with `NotImplementedError`.",
   "In `LogHistogram.kt`, read `bucketIndex` and `bucketValue`. Write `record`, `quantile` and `merge`. The 7 tests of `LogHistogramTest` pass.",
   "In `LoadTest.kt`, read `PausingServer` and `closedLoop`. Write `openLoop`: request i goes out at `i * 1_000_000 / ratePerSec` µs.",
   "Run `LyingLoadTestTest`. Through the freeze, the p99 of the closed loop stays under 10 ms, and the p99 of your open loop goes over a second.",
   "In `FanOut.kt`, write `rootLatency`: the time of each leaf, with or without a hedge, and returns the slowest of them. A leaf is one service. Then run all the tests."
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
  "prompt": "Close your notes. (1) A page asks N services, and each one is slow 1% of the time. What share of the pages is slow with 10, 100 and 1,000 services? (2) How rarely can each service be slow, so that only 1% of the pages with 100 services are slow? \n\n(3) Write the mean response time of one worker at utilization ρ, and its value at 90% busy for 10 ms of work. (4) Write Little's law, and use it for 400 requests a second at 120 ms each. Then compare with the answer.",
  "answer": {"lang": "text", "src": "(1) P(slow) = 1 - 0.99^N\n    N = 10:     about 9.6%\n    N = 100:    about 63.4%\n    N = 1,000:  almost 100%\n(2) 1 - (1 - p)^100 = 0.01  ->  p = about 0.0001\n    each service can be slow 0.01% of the time\n(3) W = S / (1 - ρ)\n    10 ms / (1 - 0.9) = 100 ms\n(4) L = λ × W\n    400 per second × 0.12 s = 48 requests inside\n"}
 },
 "recap": [
  "The response time is the work plus the wait. The wait grows like 1 / (1 - utilization): 10 ms of work took 99 ms at 90% busy.",
  "Report percentiles, and add histograms to combine servers: the average of ten p99 values said 113 ms, and the true p99 was 900 ms.",
  "A load test that waits for each answer hides a pause, so send by the clock and time each request from its planned send.",
  "With 100 services behind a page, 63% of the pages are slow. A second request helps when the servers are slow for different reasons."
 ],
 "quiz": [
  {"q": "Ten servers get equal shares of the requests. Their p99s are 20, 22, 21, 19, 25, 20, 23, 21, 22 and 400 ms. What is the p99 of all requests?",
   "options": ["59.3 ms, the average of the ten p99s",
               "21.5 ms, the median of the ten p99s",
               "Unknown: add their histograms and read it from the sum",
               "400 ms, the p99 of the slowest server"],
   "answer": 2,
   "why": "Percentiles do not combine. The p99 of all requests depends on the share of slow requests, and ten p99s do not give it. In the demo of part 5, a slow pod of this kind gave 900 ms in the sum. The average of the p99s said 113 ms."},
  {"q": "A load test with 50 threads, each in a loop of send, wait and record, reports a p99 of 12 ms. In production, the p99 is 900 ms around garbage collection pauses. What is the most likely cause?",
   "options": ["The production traffic is heavier than the test traffic",
               "The test is a closed model, and it stopped sending during the pauses",
               "The clock of the test computer runs slow",
               "A p99 has no meaning below 100,000 requests"],
   "answer": 1,
   "why": "Each of the 50 threads has one request out during a pause, and it records one slow time. Then it sends its planned requests late and times them from the late send. That is coordinated omission. In the demo of part 6, the first test gave 9.02 ms through a 1.4 s freeze."},
  {"q": "A screen asks 20 services at the same time and waits for all of them. Each service is slower than 500 ms in 0.5% of its answers, for separate reasons. What share of screens takes longer than 500 ms?",
   "options": ["About 0.5%", "About 1%", "About 10%", "About 50%"],
   "answer": 2,
   "why": "The screen is slow if any answer is slow: 1 - 0.995^20 = 0.095, about 9.5%. Each service is fast 99.5% of the time, but the screen needs all 20 to be fast at the same time."},
  {"q": "A log has 200 response times. You sort them, the quickest first. Which one is the p99?",
   "options": ["Number 99", "Number 198", "Number 200, the slowest one", "The sum divided by 200"],
   "answer": 1,
   "why": "99% of 200 is 198. So 198 of the 200 requests took this time or less. The slowest one is the maximum, and the sum divided by 200 is the average."},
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
  {"term": "Latency", "plain": "How long people wait for an answer. Some people count only the wait and not the work, so ask."},
  {"term": "Utilization", "plain": "The share of time that a worker is busy: the requests each second times the service time."},
  {"term": "Percentile (p50, p99)", "plain": "The time that a given share of requests stayed within. The p50 is the median, and the p99 describes the tail."},
  {"term": "Histogram", "plain": "Counts of the requests in each range of times. The histograms of several servers add up."},
  {"term": "Coordinated omission", "plain": "A load test that stops sending while the server stalls, and so hides the stall."},
  {"term": "Hedged request", "plain": "A second copy of a slow request to a replica, after a delay. The first answer wins."},
  {"term": "Load test", "plain": "A program that plays the customers: it sends many requests and writes down each time."}
 ],
 "explain_back": {
  "prompt": "A teammate shows a load test report with a p99 of 8 ms, and says that the payments program is ready for the holiday rush. Explain what you check before you trust it.",
  "answer": "First, the model of the load: if each connection waits for its answer before it sends the next request, the test stops sending during a pause, so I look at the max next to the p99. Second, the busy level: the waiting grows like 1 / (1 - utilization), so a p99 at 50% busy says little about 90%. Third, how the servers were combined: the histograms must be added, not the p99s averaged. Last, the fan-out: a page that waits for many requests has a much worse p99 than each request."
 },
 "deeper": {
  "minutes": 8,
  "body": "Tied requests go one step past hedges. In \"The Tail at Scale\", the client puts the request in the queue of two servers, and each server knows about the other. The first server that starts the work cancels the copy on the other server.\n\nThe wrk2 README explains how wrk2 sends at a constant rate and records each time from the planned send. It also says that HdrHistogram can correct for coordinated omission when the expected interval between requests is known."
 },
 "sources": [
  {"title": "Dean and Barroso: The Tail at Scale, Communications of the ACM 56(2), 2013", "url": TAIL},
  {"title": "wrk2: a constant throughput, correct latency recording HTTP benchmarking tool", "url": WRK2},
  {"title": "DeCandia and others: Dynamo, Amazon's highly available key-value store (SOSP 2007)", "url": DYNAMO}
 ]
}
L["stage"] = STAGE
dest = ROOT / "content/lessons/found-02.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest)
