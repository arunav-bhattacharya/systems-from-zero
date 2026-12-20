#!/usr/bin/env python3
"""The story video of found-02, "Latency, percentiles and the tail": writes content/story/found-02.json (rules:
brief/STORY.md). It continues the stage of the lesson (brief/gen/found02_stage.py): the same post office, the same
people and the same objects, and it plays alone.

The plan:
- The place: your payments service, told as a post office with one clerk. Customers come in at random, and each one needs about 10 ms of work.
- The people: Rosa, the one clerk (one worker); Ben, who tests her speed; Mia, whose coffee shop app screen waits for many clerks.
- The stake: the work stays 10 ms, but at 99% busy the mean time is 903 ms, and the numbers that the team reads hide the slow customers.
- Steps 1 to 3 (part 1): response time is work plus waiting; utilization and the curve S/(1-p) (20, 99, 903 ms); fixed work still waits; Little's law (100 inside, 80 wait for 20 connections).
- Steps 4 to 6 (part 2): ten waits and a mean near nobody (107.8 ms against a p50 of 15 ms); ten pods, the average of the p99s 113 ms against the true 900 ms; a histogram whose counts add (LogHistogram.merge).
- Steps 7 to 9 (part 3): Ben's closed tester and a freeze of 1.4 s that shows as a p99 of 9.02 ms; a sequence diagram of coordinated omission; the two fixes (open model, time from the planned send), p99 1.28 s, and the max next to the p99.
- Steps 10 to 12 (part 4): Mia's screen waits for 100 clerks, 63.2% of screens are slow; a hedge after 15 ms gives a p99 of 30 ms with 1.0% more requests; a hedge fails with a shared cause, and it needs an idempotent request.
- Steps 13 and 14 (part 5): SLI, SLO and SLA on the promise card; the error budget (43.2 minutes in 30 days), the burn rate and the page at 14.4.
- Steps 15 and 16 (all parts): how to do it on your computer (the demos and the lab); the return.
- The first fix that fails: the team averages the p99s of ten pods (113 ms), and Ben tests with a tester that waits for each answer (9.02 ms). Both hide the slow end: the true p99 is 900 ms, and the freeze is 1.4 s.
- The turn: keep histograms and add their counts; time each request from its planned send; send a hedge for fan-out; write the target as a promise with an error budget.
- The real thing: the QueueDemo, PercentileDemo, LyingLoadTestDemo and FanOutDemo outputs, LogHistogram.quantile and merge, closedLoop and openLoop, rootLatency, the SRE alert table, in code panels and one sequence diagram.
- The cost or the limit: a hedge adds requests and fails when the replicas share a cause or the request is not idempotent; a target over a window allows only a small budget; an alert on each bad window fires 144 times a day.
- The return: the rush comes again, Rosa still serves one customer at a time, and now the slow ones show. In your code, look for the place where you measure the wait of a request, and for a dashboard that averages percentiles.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from found02_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/sim/src"
LESSON = json.loads((ROOT / "content/lessons/found-02.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
SRC = {
    "hist": (LAB / "solution/kotlin/sfz/found/l02/LogHistogram.kt").read_text(),
    "load": (LAB / "solution/kotlin/sfz/found/l02/LoadTest.kt").read_text(),
    "fan": (LAB / "solution/kotlin/sfz/found/l02/FanOut.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))
             + "\n" + json.dumps(LESSON["lab"])).replace("`", ""),
    "json": json.dumps(LESSON, ensure_ascii=False),   # the commands of the try boxes
    "task": "cd labs && " + LESSON["lab"]["run"],
}


def cut(where, *lines):
    """A panel: each line, without its indent and without a "..." at either end, is in one of the sources `where`."""
    keys = where.split()
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(core in SRC.get(k, "") for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


B, M = "b", "m"
ALL = ["promise", "rosa", "room", "gauge", "budget", "trays", "ben", "mia", "clerks"]
FLOOR = ["promise", "rosa", "room", "gauge", "budget", "trays"]
BLANK = {"promise": {"rows": [], "blank": True}, "budget": {"fill": 1}}
CALM = dict(BLANK, gauge={"value": 0.5}, room={"n": 2})
BUSY = dict(BLANK, gauge={"value": 0.97}, room={"n": 14})
HIDE = {B: "hide", M: "hide"}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_CO = seq(["Ben's tester", "Rosa", "Customers"], [
    {"from": "Ben's tester", "to": "Rosa", "label": "one request"},
    {"from": "Rosa", "to": "Rosa", "label": "freeze 1.4 s"},
    {"from": "Customers", "to": "Rosa", "label": "1,400 requests", "kind": "async"},
    {"from": "Rosa", "to": "Ben's tester", "label": "answer: 1.40 s", "kind": "reply"},
    {"from": "Ben's tester", "to": "Rosa", "label": "late send: timed from here"},
], label="Coordinated omission: the tester stops sending during the freeze, and real customers do not")

STORY = {
    "slug": "found-02", "lesson": "found-02", "section": 0,
    "title": "One clerk, a long queue: latency, percentiles and the tail",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: work, waiting and a busy worker
        {"part": 0, "title": "Rosa serves one customer at a time",
         "chips": ["Response time = work + waiting", "10 ms of work each", "Queues that nobody sees"],
         "show": ALL, "set": CALM, "links": HIDE,
         "beats": [
             {"say": "Your payments service is a post office with one clerk, Rosa. Customers come in at random.",
              "mark": ["rosa"], "notes": [["top", "Rosa: one worker", "sand"]]},
             {"say": "Ben tests how fast Rosa is. Mia waits for an answer on the screen of her coffee shop app.",
              "mark": ["ben", "mia"], "notes": [["left", "Ben: the tester", "sand"], ["right", "Mia: the app", "sand"]]},
             {"say": "Rosa needs about 10 ms of work for each customer. Sometimes two customers come in together, and one of them waits.",
              "voice": "Rosa needs about ten milliseconds of work for each customer. Sometimes two customers come in together, and one of them waits.",
              "mark": ["room"], "notes": [["top", "the waiting room: a queue", "sand"]]},
             {"say": "The response time is what the caller sees: the work, plus the travel and the wait in a queue.",
              "mark": ["rosa"], "notes": [["top", "response time: work + wait", "plain"]]},
             {"say": "A program has the same queues, and you cannot see them. A request waits for a connection, a thread or the disk.",
              "mark": ["room"]},
         ]},
        {"part": 0, "title": "The work stays 10 ms, the mean reaches 903",
         "chips": ["Utilization = rate × work", "Mean 20 ms at 50%, 903 ms at 99%", "The p99 reaches 3,880 ms"],
         "show": ALL, "set": CALM, "links": HIDE,
         "code": {"title": "Output of QueueDemo", "lines": cut("box1",
             "busy   formula S/(1-p)   measured mean",
             " 50%           20 ms           20 ms",
             " 80%           50 ms           50 ms",
             " 90%          100 ms           99 ms",
             " 95%          200 ms          196 ms",
             " 99%         1000 ms          903 ms")},
         "beats": [
             {"say": "Utilization is the share of time that Rosa is busy. Fifty customers a second at 10 ms each give one half.",
              "voice": "Utilization is the share of time that Rosa is busy. Fifty customers a second at ten milliseconds each give one half.",
              "mark": ["gauge"], "notes": [["left", "utilization: 0.5", "plain"]]},
             {"say": "At 50% busy, a customer spends 20 ms in all. Make a guess: what is the mean at 99% busy?",
              "voice": "At fifty percent busy, a customer spends twenty milliseconds in all. Make a guess: what is the mean at ninety-nine percent busy?",
              "mark": ["gauge"], "line": [0, 1]},
             {"say": "The demo ran one million customers for each row. At 90% busy, the mean was 99 ms.",
              "voice": "The demo ran one million customers for each row. At ninety percent busy, the mean was ninety-nine milliseconds.",
              "mark": ["room"], "line": [3], "set": {"gauge": {"value": 0.9}, "room": {"n": 8}}},
             {"say": "At 99% busy, it was 903 ms. The p99 went from 92 ms to 3,880 ms.",
              "voice": "At ninety-nine percent busy, it was nine hundred three milliseconds. The p ninety-nine went from ninety-two milliseconds to three thousand eight hundred eighty.",
              "mark": ["room"], "line": [5], "set": {"gauge": {"value": 0.97}, "room": {"n": 14}},
              "notes": [["left", "99% busy: mean 903 ms", "danger"]]},
             {"say": "The theory of queues gives the curve: the work divided by one minus the utilization. The work stays the same, and only the wait grows.",
              "mark": ["gauge"], "line": [0], "set": {"gauge": {"value": 0.97}, "room": {"n": 14}}},
         ]},
        {"part": 0, "title": "Little's law: 100 payments inside, 80 wait",
         "chips": ["L = λ × W", "Fixed 10 ms: mean 54 ms at 90%", "A pool of 20 hides 80 waits"],
         "show": ALL, "set": BUSY, "links": HIDE,
         "code": {"title": "The lesson and QueueDemo", "lines": cut("text box1",
             "mean response time =",
             "  service time / (1 - utilization)",
             "",
             "90% busy, every request exactly 10 ms:",
             "  mean 54 ms, p99 215 ms",
             "",
             "L = λ × W")},
         "beats": [
             {"say": "What if each customer needs exactly 10 ms? At 90% busy, the mean was still 54 ms.",
              "voice": "What if each customer needs exactly ten milliseconds? At ninety percent busy, the mean was still fifty-four milliseconds.",
              "mark": ["rosa"], "line": [3, 4], "set": {"gauge": {"value": 0.9}, "room": {"n": 6}}},
             {"say": "Less wait, and the same steep curve. Random arrivals alone put customers on the chairs.",
              "mark": ["room"], "set": {"gauge": {"value": 0.9}, "room": {"n": 6}}},
             {"say": "Little's law ties the wait to a size. The number inside equals the arrival rate times the mean time inside.",
              "mark": ["room"], "line": [6], "notes": [["top", "L = λ × W", "plain"]]},
             {"say": "At 2,000 payments a second and 50 ms each, 100 payments are inside at each moment.",
              "voice": "At two thousand payments a second and fifty milliseconds each, one hundred payments are inside at each moment.",
              "mark": ["room"], "set": {"room": {"n": 20}}},
             {"say": "With a pool of 20 connections to the bank, 80 of them wait. The bank never sees that wait.",
              "voice": "With a pool of twenty connections to the bank, eighty of them wait. The bank never sees that wait.",
              "mark": ["room"], "set": {"room": {"n": 20}}, "notes": [["left", "80 wait for 20 connections", "danger"]]},
         ]},
        # ================= part 2: percentiles and histograms
        {"part": 1, "title": "Ten waits, and the mean is near nobody",
         "chips": ["Mean, p50 and p99", "Mean 107.8 ms; p50 15 ms", "The mean hides the tail"],
         "show": ALL, "set": BUSY, "links": HIDE,
         "code": {"title": "Ten response times in ms", "lines": cut("text",
             "12  13  13  14  15  15  16  18  22  940")},
         "beats": [
             {"say": "Ben writes down the waits of ten customers, in order. Nine wait 12 to 22 ms, and the tenth waits 940.",
              "voice": "Ben writes down the waits of ten customers, in order. Nine wait twelve to twenty-two milliseconds, and the tenth waits nine hundred forty.",
              "mark": ["ben"], "line": [0]},
             {"say": "The mean is 107.8 ms, and no customer waited near it.",
              "voice": "The mean is one hundred seven point eight milliseconds, and no customer waited near it.",
              "mark": ["room"], "notes": [["top", "mean 107.8 ms: nobody", "danger"]]},
             {"say": "The median, also called p50, is the middle value: 15 ms. A percentile is the time that a given share of requests stayed within.",
              "voice": "The median, also called p fifty, is the middle value: fifteen milliseconds. A percentile is the time that a given share of requests stayed within.",
              "mark": ["trays"], "notes": [["top", "p50: 15 ms", "plain"]]},
             {"say": "The p99 is the time that 99% of requests stay within. The high percentiles describe the tail, the slow end.",
              "voice": "The p ninety-nine is the time that ninety-nine percent of requests stay within. The high percentiles describe the tail, the slow end.",
              "mark": ["trays"]},
             {"say": "Ten values cannot give a p99, because it needs thousands. Amazon states its targets at the p99.9, as its Dynamo paper says.",
              "voice": "Ten values cannot give a p ninety-nine, because it needs thousands. Amazon states its targets at the p ninety-nine point nine, as its Dynamo paper says.",
              "mark": ["promise"]},
         ]},
        {"part": 1, "title": "Ten p99s average 113 ms; the truth is 900",
         "chips": ["Ten pods, one noisy neighbour", "Average of p99s 113 ms; true 900 ms", "An average of percentiles"],
         "show": ALL, "set": BUSY, "links": HIDE,
         "code": {"title": "Output of PercentileDemo", "lines": cut("box2",
             "pod   requests   mean    p50    p99",
             "  0      10000     18     18     25",
             "  8      10000     18     18     25",
             "  9      10000    157     20    900",
             "",
             "average of the ten p99s:  113 ms",
             "p99 of all 100,000 requests: 900 ms")},
         "beats": [
             {"say": "In the code, ten pods share the requests. Nine answer in 12 to 25 ms.",
              "voice": "In the code, ten pods share the requests. Nine answer in twelve to twenty-five milliseconds.",
              "mark": ["rosa"], "line": [0, 1, 2]},
             {"say": "Pod 9 shares its computer with a noisy program, and 15% of its requests take 900 ms.",
              "voice": "Pod nine shares its computer with a noisy program, and fifteen percent of its requests take nine hundred milliseconds.",
              "mark": ["room"], "line": [3]},
             {"say": "The team tries a first fix: the average of the ten p99s. Make a guess: what does it say?",
              "voice": "The team tries a first fix: the average of the ten p ninety-nines. Make a guess: what does it say?",
              "mark": ["trays"]},
             {"say": "The average of the p99s was 113 ms. The p99 of all 100,000 requests was 900 ms.",
              "voice": "The average of the p ninety-nines was one hundred thirteen milliseconds. The p ninety-nine of all one hundred thousand requests was nine hundred.",
              "mark": ["trays"], "line": [5, 6], "notes": [["left", "average 113 ms; true 900", "danger"]]},
             {"say": "The slow requests of pod 9 are 1.5% of all requests. A p99 leaves out only the slowest 1%.",
              "voice": "The slow requests of pod nine are one point five percent of all requests. A p ninety-nine leaves out only the slowest one percent.",
              "mark": ["room"]},
         ]},
        {"part": 1, "title": "Cubbies keep counts, and counts add up",
         "chips": ["`LogHistogram.merge`", "Buckets about 2% wide", "Percentiles do not add"],
         "show": ALL, "set": BUSY, "links": HIDE,
         "code": {"title": "LogHistogram.kt", "lines": cut("hist",
             "fun record(micros: Long) {",
             "  counts[bucketIndex(micros)]++",
             "fun merge(other: LogHistogram) {",
             "  for (i in counts.indices)",
             "    counts[i] += other.counts[i]",
             "fun quantile(q: Double): Long {",
             "  seen += counts[i]",
             "  if (seen >= rank) return ...")},
         "beats": [
             {"say": "So Rosa sorts the waits into cubbies, and she counts the customers in each cubby.",
              "mark": ["trays"], "line": [0, 1], "notes": [["left", "the cubbies: a histogram", "sand"]]},
             {"say": "In the code, that is a histogram. It splits the times into buckets and keeps counts, not percentiles.",
              "mark": ["trays"], "line": [0, 1]},
             {"say": "Counts add up. The histograms of ten pods add, bucket by bucket, into the histogram of all requests.",
              "mark": ["trays"], "line": [2, 3, 4], "notes": [["left", "counts add; percentiles do not", "mint"]]},
             {"say": "To read the p99, add the counts from the first bucket up to its rank.",
              "voice": "To read the p ninety-nine, add the counts from the first bucket up to its rank.",
              "mark": ["trays"], "line": [5, 6, 7]},
             {"say": "The buckets of the lab grow by about 2% each, so a value is within 1%. It needs 1,101 buckets for one microsecond to one hour.",
              "voice": "The buckets of the lab grow by about two percent each, so a value is within one percent. It needs eleven hundred one buckets for one microsecond to one hour.",
              "mark": ["trays"]},
         ]},
        # ================= part 3: coordinated omission
        {"part": 2, "title": "Ben's tester waits, so a 1.4 s freeze hides",
         "chips": ["A closed tester: 10 connections", "p99 9.02 ms; max 1.40 s", "A load test that lies"],
         "show": ALL, "set": CALM, "links": {M: "hide"},
         "code": {"title": "Output of LyingLoadTestDemo", "lines": cut("box3",
             "-- quiet server",
             "closed, timed from send ...",
             "  ... 6.23 ms    8.50 ms   10.82 ms",
             "-- server frozen for 1.4 s at t=10 s",
             "closed, timed from send ...",
             "  ... 9.02 ms   12.79 ms     1.40 s")},
         "beats": [
             {"say": "Ben tests Rosa with 10 connections. Each one sends a request, waits for the answer, and then sends the next.",
              "voice": "Ben tests Rosa with ten connections. Each one sends a request, waits for the answer, and then sends the next.",
              "mark": ["ben"], "move": [[B, "req", 0], [B, "back", 1000, "back"]],
              "notes": [["left", "1,000 requests a second", "plain"]]},
             {"say": "On a quiet day, the p99 of his tester was 6.23 ms.",
              "voice": "On a quiet day, the p ninety-nine of his tester was six point two three milliseconds.",
              "mark": ["ben"], "line": [0, 1, 2]},
             {"say": "Then Rosa freezes for 1.4 s, as a long garbage collection pause can do. Make a guess: what p99 does Ben read?",
              "voice": "Then Rosa freezes for one point four seconds, as a long garbage collection pause can do. Make a guess: what p ninety-nine does Ben read?",
              "mark": ["rosa"], "move": [[B, "req", 0]]},
             {"say": "The tester gave a p99 of 9.02 ms. Only the max, 1.40 s, showed the freeze.",
              "voice": "The tester gave a p ninety-nine of nine point zero two milliseconds. Only the max, one point four zero seconds, showed the freeze.",
              "mark": ["ben"], "line": [3, 4, 5], "notes": [["left", "p99 9.02 ms: a lie", "danger"]]},
             {"say": "Real customers do not wait for each other. At 1,000 a second, 1,400 come in during the freeze.",
              "voice": "Real customers do not wait for each other. At one thousand a second, fourteen hundred come in during the freeze.",
              "mark": ["room"], "set": {"room": {"n": 20}}, "notes": [["right", "1,400 customers come in", "danger"]]},
         ]},
        {"part": 2, "title": "The tester stops sending while Rosa freezes",
         "chips": ["A closed model", "One slow time for each connection", "Coordinated omission"],
         "flat": {"svg": SEQ_CO},
         "beats": [
             {"say": "Here is the order, from top to bottom. Each connection of Ben has one request out.",
              "n": 1, "hi": ["m0"]},
             {"say": "Rosa freezes for 1.4 s. In that time, the customers still come: 1,400 requests.",
              "voice": "Rosa freezes for one point four seconds. In that time, the customers still come: fourteen hundred requests.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "Each connection of the tester waits, and it records one slow time.",
              "n": 4, "hi": ["m3"]},
             {"say": "The requests that it planned for the freeze go out late. Each one gets its time from the late send.",
              "n": 5, "hi": ["m4"]},
             {"say": "Gil Tene, the author of wrk2, calls this coordinated omission. The tester and the server agree not to measure the bad moment.",
              "voice": "Gil Tene, the author of work two, calls this coordinated omission. The tester and the server agree not to measure the bad moment.",
              "n": 5, "hi": ["m3", "m4"]},
         ]},
        {"part": 2, "title": "From the planned send, the p99 is 1.28 s",
         "chips": ["Open model, or time from the plan", "Both fixes: p99 1.28 s", "Read the max next to the p99"],
         "callout": ["warn", "Rule", "Time each request from its planned send, and read the max next to the p99."],
         "show": ALL, "set": CALM, "links": {M: "hide"},
         "code": {"title": "LoadTest.kt", "lines": cut("load",
             "val done = server.submit(sendAt)",
             "actual.record(done - sendAt)",
             "planned.record(done - plannedAt)",
             "",
             "// the schedule never waits for an answer",
             "val sendAt = i * 1_000_000L / ratePerSec")},
         "beats": [
             {"say": "A tester that waits for each answer follows a closed model. Customers follow an open model: they come at their own rate.",
              "mark": ["ben"], "notes": [["left", "closed tester, open customers", "plain"]]},
             {"say": "Ben tries two fixes. The first keeps his loop and times each request from its planned send.",
              "mark": ["ben"], "line": [0, 1, 2]},
             {"say": "The second sends on a schedule, in an open model. The schedule never waits for an answer.",
              "mark": ["ben"], "line": [5], "move": [[B, "req", 0], [B, "req", 400], [B, "req", 800]]},
             {"say": "Both fixes gave a p99 of 1.28 s. The wrk2 README shows the same on a real web server.",
              "voice": "Both fixes gave a p ninety-nine of one point two eight seconds. The work two read me shows the same on a real web server.",
              "mark": ["ben"], "notes": [["left", "planned send: p99 1.28 s", "mint"]]},
             {"say": "One habit catches it in any report: read the max next to the p99. Then Mia's screen asks a hundred clerks at once.",
              "voice": "One habit catches it in any report: read the max next to the p ninety-nine. Then Mia's screen asks a hundred clerks at once.",
              "mark": ["mia"]},
         ]},
        # ================= part 4: fan-out and hedged requests
        {"part": 3, "title": "Mia's screen waits for 100 clerks",
         "chips": ["Fan-out: one screen, 100 leaves", "63.2% of screens are slow", "The rare tail becomes usual"],
         "show": ALL, "set": CALM, "links": {B: "hide"},
         "code": {"title": "Output of FanOutDemo", "lines": cut("box4",
             "leaves   slow requests   formula",
             "     1            1.1%      ...",
             "    10            9.5%      ...",
             "   100           63.2%      ...",
             "  1000          100.0%      ...")},
         "beats": [
             {"say": "The home screen of Mia's coffee shop app asks 100 clerks for a piece each. It waits for the last one.",
              "voice": "The home screen of Mia's coffee shop app asks one hundred clerks for a piece each. It waits for the last one.",
              "mark": ["mia"], "move": [[M, "req", 0], [M, "back", 1100, "back"]],
              "notes": [["right", "one screen, 100 clerks", "plain"]]},
             {"say": "In the code, each clerk is a leaf: a small service or a shard. A leaf answers in 5 to 15 ms, but 1 time in 100, it takes a second.",
              "voice": "In the code, each clerk is a leaf: a small service or a shard. A leaf answers in five to fifteen milliseconds, but one time in a hundred, it takes a second.",
              "mark": ["clerks"]},
             {"say": "Make a guess: what share of screens waits a full second?",
              "mark": ["mia"]},
             {"say": "All 100 leaves are fast with a chance of 0.99 to the power 100. That is 0.366, so 63.2% of screens were slow.",
              "voice": "All one hundred leaves are fast with a chance of zero point nine nine to the power one hundred. That is zero point three six six, so sixty-three point two percent of screens were slow.",
              "mark": ["mia"], "line": [3], "move": [[M, "req", 0], [M, "back", 2200, "back"]],
              "notes": [["right", "63.2% of screens slow", "danger"]]},
             {"say": "This is a fan-out, and the effect is tail latency amplification. With 1,000 leaves, each screen was slow.",
              "voice": "This is a fan-out, and the effect is tail latency amplification. With one thousand leaves, each screen was slow.",
              "mark": ["clerks"], "line": [0, 1, 2, 4]},
         ]},
        {"part": 3, "title": "A hedge after 15 ms cuts p99 to 30",
         "chips": ["A hedged request: a second copy", "p99 30 ms; 1.0% more requests", "The p99.9 stays a second"],
         "show": ALL, "set": CALM, "links": {B: "hide"},
         "code": {"title": "FanOut.kt", "lines": cut("fan",
             "for (c in calls) {",
             "  val latency = if (hedgeAfter == null ||",
             "      c.first <= hedgeAfter) {",
             "    c.first",
             "  } else {",
             "    hedges++",
             "    minOf(c.first, hedgeAfter + c.second)",
             "  slowest = maxOf(slowest, latency)")},
         "beats": [
             {"say": "Dean and Barroso give the same sums in a Google paper, The Tail at Scale. So each leaf needs a much stricter target than the screen.",
              "mark": ["clerks"], "notes": [["right", "leaves need stricter targets", "plain"]]},
             {"say": "For 1% slow screens, each of 100 leaves can be slow only 0.01% of the time.",
              "voice": "For one percent slow screens, each of one hundred leaves can be slow only one hundredth of a percent.",
              "mark": ["clerks"]},
             {"say": "Mia's screen stops the wait for the unlucky clerk. After 15 ms, it sends a copy to a second clerk, and the first answer wins.",
              "voice": "Mia's screen stops the wait for the unlucky clerk. After fifteen milliseconds, it sends a copy to a second clerk, and the first answer wins.",
              "mark": ["mia"], "line": [4, 5, 6], "move": [[M, "req", 0], [M, "ping", 700], [M, "back", 1300, "back"]]},
             {"say": "In the code, that is a hedged request. The screen waits for the slowest leaf, and a hedge makes that leaf faster.",
              "mark": ["clerks"], "line": [1, 2, 7]},
             {"say": "The p99 went down to 30 ms, with 1.0% more requests. The p99.9 stayed at a second, because sometimes both copies are slow.",
              "voice": "The p ninety-nine went down to thirty milliseconds, with one percent more requests. The p ninety-nine point nine stayed at a second, because sometimes both copies are slow.",
              "mark": ["mia"], "notes": [["right", "a hedge: p99 30 ms", "mint"]]},
         ]},
        {"part": 3, "title": "A hedge fails when the clerks share a cause",
         "chips": ["Separate causes, and idempotent", "Shared slowness: p99 1000 ms", "A payment needs a key"],
         "show": ALL, "set": CALM, "links": {B: "hide"},
         "code": {"title": "Output of FanOutDemo", "lines": cut("box4",
             "...p50       p99     p99.9...",
             "no hedging",
             "  ...1000 ms    1000 ms    1000 ms...",
             "hedge after 15 ms",
             "  ...  23 ms      30 ms    1000 ms...",
             "hedge, slowness shared",
             "  ...1000 ms    1000 ms    1000 ms...")},
         "beats": [
             {"say": "A hedge needs two conditions. First, the clerks are slow for separate reasons.",
              "mark": ["clerks"], "line": [0, 1, 2, 3, 4]},
             {"say": "With a shared cause, such as one bad release on each replica, the hedge is slow too. The demo gave a p99 of 1000 ms.",
              "voice": "With a shared cause, such as one bad release on each replica, the hedge is slow too. The demo gave a p ninety-nine of one thousand milliseconds.",
              "mark": ["clerks"], "line": [5, 6], "notes": [["right", "shared cause: no help", "danger"]]},
             {"say": "Second, the request must be safe to run twice. In the code, that is an idempotent request.",
              "mark": ["mia"]},
             {"say": "A read is idempotent. A card payment is idempotent only with an idempotency key that the bank checks.",
              "mark": ["mia"], "notes": [["right", "a payment needs a key", "plain"]]},
             {"say": "So how slow is too slow? Rosa's manager writes it down.",
              "mark": ["promise"]},
         ]},
        # ================= part 5: the promise and the error budget
        {"part": 4, "title": "The promise card names a measurement and a target",
         "chips": ["SLI, SLO and SLA", "99.9% within 300 ms, over 30 days", "Measured in the wrong place"],
         "show": ALL, "set": {"gauge": {"value": 0.5}, "room": {"n": 2}, "budget": {"fill": 1}}, "links": HIDE,
         "code": {"title": "The Google SRE book, in the lesson", "lines": cut("text",
             "the share of card payments that get",
             "a good answer within 300 ms,",
             "measured at the load balancer.",
             "",
             "99.9% of card payments are good",
             "over 30 days.")},
         "beats": [
             {"say": "The manager writes a promise on a card. 99.9% of payments get a good answer within 300 ms, over 30 days.",
              "voice": "The manager writes a promise on a card. Ninety-nine point nine percent of payments get a good answer within three hundred milliseconds, over thirty days.",
              "mark": ["promise"], "notes": [["top", "the promise: a target", "sand"]]},
             {"say": "In the code, the measurement is a service level indicator, an SLI. It is exact: the share of good answers, measured at the load balancer.",
              "voice": "In the code, the measurement is a service level indicator, an S L I. It is exact: the share of good answers, measured at the load balancer.",
              "mark": ["promise"], "line": [0, 1, 2]},
             {"say": "At the load balancer, you see the waits in queues and on the network. Inside one server, you do not.",
              "mark": ["room"]},
             {"say": "The target for the SLI is a service level objective, an SLO. Over a window of 30 days, it is 99.9%.",
              "voice": "The target for the S L I is a service level objective, an S L O. Over a window of thirty days, it is ninety-nine point nine percent.",
              "mark": ["promise"], "line": [4, 5]},
             {"say": "A service level agreement, an SLA, is a contract with consequences. With no consequence, it is an SLO.",
              "voice": "A service level agreement, an S L A, is a contract with consequences. With no consequence, it is an S L O.",
              "mark": ["promise"]},
         ]},
        {"part": 4, "title": "The error budget allows 43.2 minutes a month",
         "chips": ["Error budget and burn rate", "99.9% over 30 days: 43.2 minutes", "An alert on each bad window"],
         "show": ALL, "set": {"gauge": {"value": 0.5}, "room": {"n": 2}, "budget": {"fill": 1}}, "links": HIDE,
         "code": {"title": "SRE Workbook alerts, 99.9% SLO", "lines": cut("text",
             "| Alert | Long window | Short window |",
             "| Page | 1 hour | 5 minutes | 14.4 | 2% |",
             "| Page | 6 hours | 30 minutes | 6 | 5% |",
             "| Ticket | 3 days | 6 hours | 1 | 10% |")},
         "beats": [
             {"say": "The 0.1% that can go wrong is the error budget. Over 30 days, it allows 43.2 minutes of full outage.",
              "voice": "The zero point one percent that can go wrong is the error budget. Over thirty days, it allows forty-three point two minutes of full outage.",
              "mark": ["budget"], "notes": [["right", "budget: 43.2 minutes", "plain"]]},
             {"say": "At 99.99%, it is 4.32 minutes, and at 99.999%, 26 seconds. The budget changes an argument into arithmetic.",
              "voice": "At four nines, it is four point three two minutes, and at five nines, twenty-six seconds. The budget changes an argument into arithmetic.",
              "mark": ["budget"]},
             {"say": "The burn rate tells you when to wake a person. A burn rate of 1 spends the budget in 30 days, and a full outage burns at 1,000.",
              "voice": "The burn rate tells you when to wake a person. A burn rate of one spends the budget in thirty days, and a full outage burns at one thousand.",
              "mark": ["budget"], "set": {"budget": {"fill": 0.6}}},
             {"say": "The SRE Workbook pages at a burn rate of 14.4, over one hour and five minutes.",
              "voice": "The S R E Workbook pages at a burn rate of fourteen point four, over one hour and five minutes.",
              "mark": ["budget"], "line": [0, 1], "set": {"budget": {"fill": 0.4}},
              "notes": [["right", "page at burn 14.4", "danger"]]},
             {"say": "An alert on each bad window of 10 minutes fires up to 144 times a day. And the SLO still holds.",
              "voice": "An alert on each bad window of ten minutes fires up to one hundred forty-four times a day. And the S L O still holds.",
              "mark": ["budget"], "set": {"budget": {"fill": 0.4}}, "line": [2, 3]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle and the JDK", "19 tests fail at first", "No Docker needed"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task json text",
             "cd labs",
             "./gradlew :sim:demo -Pmain=sfz.found.l02.demo.QueueDemoKt",
             "... -Pmain=sfz.found.l02.demo.PercentileDemoKt",
             "... -Pmain=sfz.found.l02.demo.LyingLoadTestDemoKt",
             "... -Pmain=sfz.found.l02.demo.FanOutDemoKt",
             "./gradlew :sim:test --tests 'sfz.found.l02.*'",
             "all 19 tests failed with NotImplementedError",
             "sim/src/main/kotlin/sfz/found/l02/LogHistogram.kt",
             "sim/src/main/kotlin/sfz/found/l02/LoadTest.kt",
             "sim/src/main/kotlin/sfz/found/l02/FanOut.kt",
             "All 19 tests in LogHistogramTest,",
             "LyingLoadTestTest and FanOutTest pass.")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the four demos with Gradle.",
              "voice": "Now do it on your own computer. From the labs folder, run the four demos with Gradle.",
              "line": [0, 1, 2, 3, 4]},
             {"say": "Then run the lab tests. On the test Mac, all 19 tests failed at first.",
              "voice": "Then run the lab tests. On the test Mac, all nineteen tests failed at first.",
              "line": [5, 6]},
             {"say": "In `LogHistogram.kt`, write `record`, `quantile` and `merge`.",
              "voice": "In log histogram dot K T, write record, quantile and merge.",
              "line": [7]},
             {"say": "In `LoadTest.kt`, write the open loop. In `FanOut.kt`, write the time of the root, with and without a hedge.",
              "voice": "In load test dot K T, write the open loop. In fan out dot K T, write the time of the root, with and without a hedge.",
              "line": [8, 9]},
             {"say": "Run the tests until all 19 pass.",
              "voice": "Run the tests until all nineteen pass.",
              "line": [10, 11]},
         ]},
        {"part": 4, "title": "The rush comes again, and the slow ones show",
         "chips": ["Histograms, plan times, hedges", "A promise with a budget", "Where do you measure the wait?"],
         "show": ALL, "set": {"gauge": {"value": 0.9}, "room": {"n": 8}, "budget": {"fill": 0.8}},
         "code": {"title": "In your world", "lines": cut("text",
             "A Grafana panel that averages the p99",
             "of each pod shows a number that no",
             "request had; plot the p99 of the summed",
             "histogram buckets.",
             "A load test whose threads each wait for",
             "the answer is a closed model, so check",
             "its max next to its p99.")},
         "beats": [
             {"say": "The rush comes again. Rosa still serves one customer at a time, and the chairs fill.",
              "mark": ["room"], "move": [[B, "req", 0], [B, "back", 1000, "back"]]},
             {"say": "Now the slow customers show. The cubbies add up, Ben times each request from its plan, and Mia's screen sends hedges.",
              "mark": ["trays"], "move": [[M, "req", 0], [M, "ping", 700], [M, "back", 1300, "back"]],
              "notes": [["left", "the slow ones show", "mint"]]},
             {"say": "Each fix has a cost: a hedge adds requests, and the promise allows only a small budget.",
              "mark": ["budget"], "notes": [["right", "a small budget", "plain"]]},
             {"say": "In your code, look for a dashboard that averages the p99 of each pod. Plot the p99 of the summed histogram buckets.",
              "voice": "In your code, look for a dashboard that averages the p ninety-nine of each pod. Plot the p ninety-nine of the summed histogram buckets.",
              "mark": ["trays"], "line": [0, 1, 2, 3]},
             {"say": "Then find where your code measures the wait of a request. Check the max of each load test next to its p99.",
              "voice": "Then find where your code measures the wait of a request. Check the max of each load test next to its p ninety-nine.",
              "mark": ["room"], "line": [4, 5, 6], "notes": [["top", "where do you measure?", "sand"]]},
         ]},
    ],
}


OK_ING = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking", "something", "during", "everything", "anything"}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            if re.search(r"[^\x00-\x7f]", t):
                bad.append(f"step {s + 1} beat {b + 1}: a letter that is not plain ASCII in the voice")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in OK_ING:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
                elif "show" in st and k not in st["show"] + [a for x in st["beats"][:b + 1] for a in x.get("add", [])]:
                    bad.append(f"step {s + 1} beat {b + 1}: {k} is marked and not shown")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/found-02.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    coded = sum(1 for st in STORY["steps"] if st.get("code") or (st.get("flat") or {}).get("code"))
    flats = sum(1 for st in STORY["steps"] if (st.get("flat") or {}).get("svg"))
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {coded} with code, {flats} sequence, "
          f"{words} spoken words, about {words / 150:.1f} min")
