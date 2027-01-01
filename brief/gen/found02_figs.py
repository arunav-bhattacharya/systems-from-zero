"""The four figures of the page found-02. Each number is from a demo of labs/sim (brief/runs/found-02/film.log)."""
from fig2 import bars, sequence, figure

ROWS0 = [("50% busy", 20, "20 ms", "mint"), ("80% busy", 50, "50 ms", "mint"), ("90% busy", 99, "99 ms", "mint"),
         ("95% busy", 196, "196 ms", "mint"), ("99% busy", 903, "903 ms", "mint")]
L0 = ("Bar chart of the measured average response time of one worker with 10 ms of work: 20 ms at 50% busy, 50 ms at 80%, "
      "99 ms at 90%, 196 ms at 95% and 903 ms at 99%.")
FIG0 = figure(
    "The work stays 10 ms, and the average response time goes from 20 ms to 903 ms",
    "The average response time of one worker at five levels of busy, 1,000,000 simulated requests each.",
    bars(ROWS0, 903, L0, 2), bars(ROWS0, 903, L0, 2, wide=False),
    "QueueDemo, a seeded simulation, so each run prints the same numbers. The rule S / (1 - utilization) "
    "gives 20, 50, 100, 200 and 1000 ms.")

ROWS1 = [("p99, all requests", 900, "900 ms", "lilac"), ("Average of 10 p99s", 113, "113 ms", "lilac"),
         ("Mean, all requests", 32, "32 ms", "lilac"), ("p50, all requests", 19, "19 ms", "lilac")]
L1 = ("Bar chart for 100,000 requests on ten servers: the p99 of all requests is 900 ms, the average of the ten p99s is "
      "113 ms, the mean is 32 ms and the p50 is 19 ms.")
FIG1 = figure(
    "The average of ten p99 values says 113 ms, and the p99 of all requests is 900 ms",
    "Four numbers from the same 100,000 requests on ten servers, in ms.",
    bars(ROWS1, 900, L1, 0), bars(ROWS1, 900, L1, 0, wide=False),
    "PercentileDemo, a seeded simulation. Server 9 sends 15% of its requests to 900 ms; that is 1.5% of "
    "all requests.")

def fig2(wide):
    return sequence(
        "Sequence with three parties: the test that waits sends one request on each connection, and the server stops "
        "for 1.4 s. Customers send 1,400 requests on time, and each waits up to 1.4 s. The test gets 10 slow "
        "answers, then sends its planned requests late, and times them from the late send, so they look fast.",
        [(("Test that waits", "Test"), "sky"), ("Server", "mint"), ("Customers", "peach")],
        [("call", 0, 1, ("1 request on each connection", "10 requests")),
         ("note", 1, "pause: 1.4 s", "stone"),
         ("call", 2, 1, ("1,400 requests on time", "1,400 on time")),
         ("reply", 1, 2, ("each waits up to 1.4 s", "wait up to 1.4 s")),
         ("reply", 1, 0, ("10 slow answers", "10 slow")),
         ("call", 0, 1, ("planned requests, late", "late sends")),
         ("reply*", 1, 0, ("timed from the late send", "fast times"))], wide=wide)


FIG2 = figure(
    "In the pause, the test that waits sends nothing, and its late requests look fast",
    "The messages around a pause of 1.4 s, from the top to the bottom.",
    fig2(True), fig2(False),
    "LyingLoadTestDemo, a simulated clock. The p99 was 9.02 ms timed from the send, and 1.28 s timed "
    "from the plan or sent by the clock. The slowest was 1.40 s in each test.")

ROWS3 = [("1,000 services", 100, "100.0%", "sky"), ("100 services", 63.2, "63.2%", "sky"),
         ("10 services", 9.5, "9.5%", "sky"), ("1 service", 1.1, "1.1%", "sky")]
L3 = ("Bar chart of the share of slow pages when each service is slow 1 time in 100: 100.0% with 1,000 services, 63.2% "
      "with 100, 9.5% with 10 and 1.1% with 1.")
FIG3 = figure(
    "With 100 services, 63% of pages wait for one slow service",
    "The share of pages that take a second, when each service is slow 1 time in 100.",
    bars(ROWS3, 100, L3, 1), bars(ROWS3, 100, L3, 1, wide=False),
    "FanOutDemo, a seeded simulation. The formula 1 - 0.99^N gives 1.0%, 9.6%, 63.4% and 100.0%.")
